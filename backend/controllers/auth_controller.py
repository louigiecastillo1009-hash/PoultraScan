from datetime import timedelta
import logging
import os

from sqlalchemy.orm import Session
from fastapi import status, Response, HTTPException, Request
from fastapi.responses import JSONResponse
from starlette.background import BackgroundTask
from database.database import SessionLocal
from utils.jwt_handler import ACCESS_TOKEN_EXPIRE_MINUTES
from services.user_service import UserService, EmailVerificationError
from middleware.auth_middleware import optional_user_id
from utils.rate_limit import enforce, resend_limiter, verify_limiter
from services.notification_service import NotificationService
from services.email_service import EmailService, app_url
from utils.google_auth import get_google_user_info
from utils.jwt_handler import create_access_token
from schemas.user_schema import (
    RegisterUserSchema,
    LoginUserSchema,
    UserResponseSchema,
    ForgotPasswordSchema,
    VerifyResetCodeSchema,
    ResetPasswordSchema,
    VerifyEmailSchema,
    ResendVerificationSchema,
)
from schemas.notification_schema import CreateNotificationSchema

logger = logging.getLogger(__name__)

REMEMBER_ME_EXPIRE_DAYS = 30
DEFAULT_SESSION_MAX_AGE = ACCESS_TOKEN_EXPIRE_MINUTES * 60  # matches the JWT's exp
REMEMBER_ME_MAX_AGE = 60 * 60 * 24 * REMEMBER_ME_EXPIRE_DAYS


def _send_welcome_email_task(user_id: int, email: str, name: str) -> None:
    """Runs after the login response is sent, so email never slows/breaks login."""
    try:
        EmailService.send_welcome_email(email, name)
    except Exception as exc:
        logger.warning("Failed to send welcome email to %s: %s", email, exc)
        db = SessionLocal()
        try:
            UserService.release_welcome_email(db, user_id)
        except Exception as release_exc:
            logger.warning("Could not reset welcome flag for user %s: %s", user_id, release_exc)
        finally:
            db.close()


def _welcome_email_task_for(db: Session, user) -> BackgroundTask | None:
    """Return a background task for the user's first login, or None."""
    if getattr(user, "welcome_email_sent_at", None) is not None:
        return None
    if not EmailService.is_configured():
        # Don't mark users as welcomed when email can't actually be sent.
        return None
    try:
        if not UserService.claim_welcome_email(db, user.id):
            return None
    except Exception as exc:
        db.rollback()
        logger.warning("Could not claim welcome email for user %s: %s", user.id, exc)
        return None
    return BackgroundTask(
        _send_welcome_email_task, user.id, user.email, user.fullname or user.username
    )


def _is_production() -> bool:
    return os.getenv("APP_ENV", "DEVELOPMENT").strip().upper() == "PRODUCTION"


def _send_verification_email_task(email: str, token: str, name: str) -> None:
    """Runs after the response is sent so a slow/failed email never breaks sign-up.

    If the user never receives it, they can use "Resend verification email".
    """
    if not EmailService.is_configured():
        if _is_production():
            logger.error("Brevo is not configured; verification email to %s was NOT sent", email)
        else:
            # Local dev without Brevo: print the link so you can still verify.
            logger.warning(
                "[DEV] Brevo not configured. Verification link for %s: %s/verify-email?token=%s",
                email, app_url(), token,
            )
        return
    try:
        EmailService.send_verification_email(email, token, name)
    except Exception as exc:
        logger.warning("Failed to send verification email to %s: %s", email, exc)


def _set_session_cookie(response, token: str, max_age: int) -> None:
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        samesite="none",
        secure=True,
        max_age=max_age,
    )


def _session_response(db: Session, user, content: dict) -> JSONResponse:
    """A fresh session for `user` (same token, cookie and first-login hooks as a normal login)."""
    token = UserService.generate_token_for_user(user)
    NotificationService.create(db, CreateNotificationSchema(
        user_id=user.id,
        title="Logged in",
        message=f"You logged in as {user.username}.",
    ))
    response = JSONResponse(
        status_code=status.HTTP_200_OK,
        content={**content, "access_token": token},
        background=_welcome_email_task_for(db, user),
    )
    _set_session_cookie(response, token, DEFAULT_SESSION_MAX_AGE)
    return response


class AuthController:

    @staticmethod
    def register(user: RegisterUserSchema, db: Session):
        new_user = UserService.register(db, user)
        token = UserService.create_email_verification_token(db, new_user)
        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={
                "message": "Account created. Check your email for a link to verify your address.",
                "verification_required": True,
                "user": UserResponseSchema.model_validate(new_user).model_dump(mode="json")
            },
            background=BackgroundTask(
                _send_verification_email_task,
                new_user.email, token, new_user.fullname or new_user.username,
            ),
        )

    @staticmethod
    def verify_email(payload: VerifyEmailSchema, request: Request, db: Session):
        """Verify the address, then sign the person in with the normal session mechanism.

        The link token is only ever used to prove ownership of the address; the session is a fresh
        access token issued by the same code path as login, never the link token itself.
        """
        enforce(verify_limiter, request, "verify")
        try:
            user = UserService.verify_email_token(db, payload.token)
        except EmailVerificationError as exc:
            return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail, "code": exc.code})

        verified = {"message": "Email verified.", "verified": True}

        # Another account is already signed in in this browser: never switch silently.
        signed_in_as = optional_user_id(request)
        if signed_in_as is not None and signed_in_as != user.id:
            return JSONResponse(status_code=status.HTTP_200_OK,
                                content={**verified, "session": False, "reason": "OTHER_ACCOUNT_SIGNED_IN"})

        try:
            response = _session_response(db, user, {**verified, "session": True})
        except Exception:
            # Verified is saved; only the sign-in failed. The person can sign in normally.
            logger.exception("session creation failed after verifying user %s", user.id)
            return JSONResponse(status_code=status.HTTP_200_OK,
                                content={**verified, "session": False, "reason": "SESSION_FAILED"})
        return response

    @staticmethod
    def resend_verification(payload: ResendVerificationSchema, request: Request, db: Session):
        enforce(resend_limiter, request, "resend")
        # Same response no matter what, so this can't be used to discover
        # which emails are registered or already verified.
        generic = JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "message": "If that account exists and isn't verified yet, we've sent a new verification link.",
            },
        )

        user = UserService.find_by_email(db, payload.email)
        if not user or user.email_verified_at is not None:
            return generic
        if not UserService.can_resend_verification(user):
            return generic

        token = UserService.create_email_verification_token(db, user)
        generic.background = BackgroundTask(
            _send_verification_email_task,
            user.email, token, user.fullname or user.username,
        )
        return generic

    @staticmethod
    def login(credentials: LoginUserSchema, db: Session):
        user = UserService.verify_login(db, credentials.email, credentials.password)

        if credentials.remember_me:
            token = UserService.generate_token_for_user(
                user, expires_delta=timedelta(days=REMEMBER_ME_EXPIRE_DAYS)
            )
            cookie_max_age = REMEMBER_ME_MAX_AGE
        else:
            token = UserService.generate_token_for_user(user)
            cookie_max_age = DEFAULT_SESSION_MAX_AGE

        NotificationService.create(db, CreateNotificationSchema(
            user_id=user.id,
            title="Logged in",
            message=f"You logged in as {user.username}."
        ))

        response = JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"message": "Login successful", "access_token": token},
            background=_welcome_email_task_for(db, user),
        )
        response.set_cookie(
            key="access_token",
            value=token,
            httponly=True,
            samesite="none",
            secure=True,
            max_age=cookie_max_age
        )
        return response

    @staticmethod
    def logout(response: Response, user_id: int, db: Session):
        NotificationService.create(db, CreateNotificationSchema(
            user_id=user_id,
            title="Logged out",
            message="You logged out."
        ))
        response.delete_cookie(
            "access_token",
            httponly=True,
            samesite="none",
            secure=True,
        )
        return {"message": "Logout successful"}

    @staticmethod
    def get_current(user_id: int, db: Session):
        user = UserService.find_by_id(db, user_id)
        return UserResponseSchema.model_validate(user)

    @staticmethod
    def forgot_password(payload: ForgotPasswordSchema, db: Session):
        if not UserService.find_by_email(db, payload.email):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        token = UserService.create_reset_token(db, payload.email)

        if token:
            # Email the code directly from the backend. If the send actually fails
            # (provider/config problem), surface a clean 502 instead of silently
            # telling the user the email was sent.
            try:
                EmailService.send_reset_password_code(payload.email, token)
            except HTTPException:
                raise
            except Exception as exc:
                logger.warning("Failed to send password reset code to %s: %s", payload.email, exc)
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail="We couldn't send the password reset email right now. Please try again in a few minutes or contact support.",
                )

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "message": "If that email exists, a reset link has been generated.",
            }
        )

    @staticmethod
    def verify_reset_code(payload: VerifyResetCodeSchema, db: Session):
        if not UserService.is_reset_token_valid(db, payload.token):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired reset code",
            )
        return {"message": "Reset code verified successfully"}

    @staticmethod
    def reset_password(payload: ResetPasswordSchema, db: Session):
        UserService.reset_password_with_token(db, payload.token, payload.new_password)
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"message": "Password reset successfully"}
        )

    @staticmethod
    async def google_login(credential: str, db: Session):
        # `credential` here is the Google access_token from useGoogleLogin (not an ID token)
        userinfo = await get_google_user_info(credential)
        user = UserService.find_or_create_google_user(
            db,
            email=userinfo["email"],
            fullname=userinfo.get("name", ""),
            avatar_url=userinfo.get("picture"),
        )
        token = UserService.generate_token_for_user(user)

        NotificationService.create(db, CreateNotificationSchema(
            user_id=user.id,
            title="Logged in",
            message=f"You logged in as {user.username}."
        ))

        response = JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"message": "Login successful", "access_token": token},
            background=_welcome_email_task_for(db, user),
        )
        response.set_cookie(
            key="access_token",
            value=token,
            httponly=True,
            samesite="none",
            secure=True,
            max_age=DEFAULT_SESSION_MAX_AGE
        )
        return response