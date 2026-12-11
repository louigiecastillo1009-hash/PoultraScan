from fastapi import Request, HTTPException, status

from utils.jwt_handler import decode_token


def get_current_user_id(request: Request) -> int:
    token = request.cookies.get("access_token")

    # iOS Safari blocks cross-site cookies, so clients may send the token
    # as a Bearer header instead.
    if not token:
        auth_header = request.headers.get("Authorization", "")
        if auth_header.lower().startswith("bearer "):
            token = auth_header[7:].strip() or None

    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

    try:
        payload = decode_token(token)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")

    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")

    return int(user_id)


def optional_user_id(request: Request) -> int | None:
    """Who the browser is already signed in as, or None. Never raises."""
    try:
        return get_current_user_id(request)
    except HTTPException:
        return None
