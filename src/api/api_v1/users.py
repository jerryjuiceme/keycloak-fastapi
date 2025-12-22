import logging
from fastapi import APIRouter

from .dependencies import CurrentUserDep
from src.core.schemas.message import ApiOutputMessage
from src.core.schemas.user import (
    UserRead,
    UserRequestUpdate,
    UserUpdate,
)
from src.core.services import UserServiceDep
from src.exceptions import RecordNotFound


router = APIRouter(prefix="/users", tags=["users"])

logger = logging.getLogger(__name__)


@router.get("/me")
async def get_user_info(
    user: CurrentUserDep,
    service: UserServiceDep,
) -> ApiOutputMessage[UserRead]:
    existing_user = await service.get_user(id=user["sub"])
    if not existing_user:
        raise RecordNotFound(detail="User not found")
    return ApiOutputMessage(data=existing_user, status="Ok")


@router.patch("/{user_id}")
async def update_user_info(
    user: CurrentUserDep,
    user_id: str,
    user_data: UserRequestUpdate,
    service: UserServiceDep,
) -> dict:
    existing_user = await service.get_user(id=user["sub"])
    if not existing_user:
        raise RecordNotFound(detail="User not found")
    new_user_data = user_data.model_dump()
    new_user_data["id"] = user_id
    user_to_update = UserUpdate.model_validate(new_user_data)
    await service.update_user(user_id=user["sub"], user_update=user_to_update)
    return {"status": "ok", "message": "User updated successfully"}


@router.delete("/{user_id}")
async def delete_user(
    user_id: str,
    service: UserServiceDep,
):
    await service.delete_user(user_id)
    return {"status": "ok", "message": "User deleted successfully"}
