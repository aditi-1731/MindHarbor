from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_active_user
from app.core.cookies import clear_refresh_cookie
from app.database.session import get_db
from app.models.user import User
from app.schemas.auth import AccountDeleteRequest, UserOut, UserProfileUpdate
from app.services.user_service import delete_user_account, update_user_profile

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_active_user)):
    return current_user


@router.patch("/me", response_model=UserOut)
def update_me(
    profile_in: UserProfileUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return update_user_profile(db, current_user, profile_in)


@router.delete("/me", status_code=status.HTTP_200_OK)
def delete_me(
    payload: AccountDeleteRequest,
    response: Response,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    delete_user_account(db, current_user, payload.password)
    clear_refresh_cookie(response)
    return {"status": "ok", "message": "Account and all associated data permanently deleted."}
