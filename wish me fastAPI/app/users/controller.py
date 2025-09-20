from fastapi import APIRouter, status

from ..database.core import DbSession
from . import services, user_model
from ..auth.services import CurrentUser

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)

@router.get("/me", response_model=user_model.UserResponse)
def get_current_user(current_user: CurrentUser, db: DbSession):
    user = services.get_user_by_id(current_user.user_id, db)
    return services.make_user_response(user)


@router.put("/reset-password", status_code=status.HTTP_200_OK)
def reset_password(
    password_change: user_model.PasswordUpdateRequest,
    db: DbSession,
    current_user: CurrentUser,
):
    services.update_user_password(current_user.user_id, password_change, db)
