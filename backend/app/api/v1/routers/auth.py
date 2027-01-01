from fastapi import APIRouter, Cookie, Depends, Response, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_active_user
from app.core.cookies import REFRESH_COOKIE_NAME, clear_refresh_cookie, set_refresh_cookie
from app.database.session import get_db
from app.models.user import User
from app.schemas.auth import PasswordChangeRequest, Token, UserLogin, UserRegister
from app.services.auth_service import (
    authenticate_user,
    build_access_token_response,
    change_user_password,
    register_user,
)
from app.services.token_service import (
    InvalidRefreshTokenError,
    revoke_refresh_token,
    verify_and_rotate_refresh_token,
)
from app.services.user_service import export_user_data

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(user_in: UserRegister, response: Response, db: Session = Depends(get_db)):
    token_response, raw_refresh = register_user(db, user_in)
    set_refresh_cookie(response, raw_refresh)
    return token_response


@router.post("/login", response_model=Token)
def login(credentials: UserLogin, response: Response, db: Session = Depends(get_db)):
    token_response, raw_refresh = authenticate_user(db, credentials)
    set_refresh_cookie(response, raw_refresh)
    return token_response


def _unauthorized_and_clear_cookie(detail: str) -> JSONResponse:
    """Return a 401 JSONResponse with the refresh cookie cleared (raising HTTPException drops response headers)."""
    error_response = JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"detail": detail},
    )
    clear_refresh_cookie(error_response)
    return error_response


@router.post("/refresh", response_model=Token)
def refresh_token(
    response: Response,
    db: Session = Depends(get_db),
    refresh_cookie: str | None = Cookie(default=None, alias=REFRESH_COOKIE_NAME),
):
    if not refresh_cookie:
        return _unauthorized_and_clear_cookie("Refresh token missing.")

    try:
        result = verify_and_rotate_refresh_token(db, refresh_cookie)
    except InvalidRefreshTokenError as exc:
        return _unauthorized_and_clear_cookie(str(exc))

    user = db.query(User).filter(User.id == result.user_id).first()
    if user is None or not user.is_active:
        return _unauthorized_and_clear_cookie("Invalid refresh token.")

    # Set replacement cookie only when a real rotation occurred (not during the grace window)
    if not result.in_grace and result.new_raw_token is not None:
        set_refresh_cookie(response, result.new_raw_token)

    return build_access_token_response(result.user_id)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    response: Response,
    db: Session = Depends(get_db),
    refresh_cookie: str | None = Cookie(default=None, alias=REFRESH_COOKIE_NAME),
):
    if refresh_cookie:
        revoke_refresh_token(db, refresh_cookie)
    clear_refresh_cookie(response)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response


@router.post("/change-password", status_code=status.HTTP_200_OK)
def change_password(
    payload: PasswordChangeRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    change_user_password(db, current_user, payload.current_password, payload.new_password)
    return {"status": "ok", "message": "Password updated successfully."}


@router.get("/export")
def export_my_data(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return export_user_data(db, current_user)
