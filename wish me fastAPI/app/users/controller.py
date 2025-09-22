from fastapi import APIRouter

from ..database.core import DbSession
from . import services
from .user_model import UserResponse
from ..auth.services import CurrentUser

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)

@router.get("/me", response_model=UserResponse)
def get_current_user(current_user: CurrentUser, db: DbSession):
    user = services.get_user_by_id(current_user.user_id, db)
    return services.make_user_response(user)
