from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session

from database.database import get_db
from controllers.auth_controller import AuthController
from schemas.user_schema import (
    RegisterUserSchema,
    LoginUserSchema,
    ForgotPasswordSchema,
    VerifyResetCodeSchema,
    ResetPasswordSchema,
    GoogleLoginSchema,
    VerifyEmailSchema,
    ResendVerificationSchema,
)
from middleware.auth_middleware import get_current_user_id

router = APIRouter(
    prefix="/api/auth",
    tags=["Auth"]
)


@router.post("/register")
def register(
    user: RegisterUserSchema,
    db: Session = Depends(get_db)
):
    return AuthController.register(user, db)


@router.post("/verify-email")
def verify_email(
    payload: VerifyEmailSchema,
    request: Request,
    db: Session = Depends(get_db)
):
    return AuthController.verify_email(payload, request, db)


@router.post("/resend-verification")
def resend_verification(
    payload: ResendVerificationSchema,
    request: Request,
    db: Session = Depends(get_db)
):
    return AuthController.resend_verification(payload, request, db)


@router.post("/login")
def login(
    credentials: LoginUserSchema,
    db: Session = Depends(get_db)
):
    return AuthController.login(credentials, db)


@router.post("/logout")
def logout(
    response: Response,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    return AuthController.logout(response, current_user_id, db)

@router.get("/me")
def get_current_user(
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    return AuthController.get_current(current_user_id, db)


@router.post("/forgot-password")
def forgot_password(
    payload: ForgotPasswordSchema,
    db: Session = Depends(get_db)
):
    return AuthController.forgot_password(payload, db)


@router.post("/verify-reset-code")
def verify_reset_code(
    payload: VerifyResetCodeSchema,
    db: Session = Depends(get_db)
):
    return AuthController.verify_reset_code(payload, db)


@router.post("/reset-password")
def reset_password(
    payload: ResetPasswordSchema,
    db: Session = Depends(get_db)
):
    return AuthController.reset_password(payload, db)


@router.post("/google")
async def google_login(
    payload: GoogleLoginSchema,
    db: Session = Depends(get_db)
):
    return await AuthController.google_login(payload.credential, db)