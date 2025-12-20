import logging
from typing import Annotated
import uuid
from fastapi import APIRouter, Form, HTTPException

from src.core.schemas.message import ApiOutputMessage
from src.core.schemas.user import UserCreate, UserCreateWithID, UserRead
from src.core.services import UserServiceDep
from src.exceptions import UserAlreadyExistsException


router = APIRouter(prefix="/users", tags=["users"])

logger = logging.getLogger(__name__)


@router.get("/users")
async def users(
    service: UserServiceDep,
) -> ApiOutputMessage[list[UserRead]]:
    users = await service.get_all_users()
    if not users:
        return ApiOutputMessage(data=[], message="No users found")
    return ApiOutputMessage(data=users, message="Users found")


@router.post("/register")
async def register(
    user: Annotated[UserCreate, Form()],
    service: UserServiceDep,
):
    existing_user = await service.check_email(email=user.email)
    if existing_user:
        # raise HTTPException(status_code=409, detail="User already exists")
        raise UserAlreadyExistsException
    user_id = str(uuid.uuid4())
    user_data = user.model_dump()
    user_data["id"] = user_id
    new_user = UserCreateWithID.model_validate(user_data)
    await service.check_and_create_user(id=user_id, user_data=new_user)
    return {"status": "ok", "message": "User registered successfully"}


@router.delete("/{user_id}")
async def delete_user(
    user_id: str,
    service: UserServiceDep,
):
    await service.delete_user(user_id)
    return {"status": "ok", "message": "User deleted successfully"}
