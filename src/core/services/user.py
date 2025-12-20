from dataclasses import dataclass
import logging
import uuid
from src.core.repositories import UserRepository
from src.core import schemas as sh
from src.exceptions import RecordNotFound

logger = logging.getLogger(__name__)


@dataclass
class UserService:
    repository: UserRepository

    async def get_user(self, id: str | uuid.UUID) -> sh.UserRead | None:
        user_id = self.check_uuid(id)
        return await self.repository.get_by_id(id=user_id)

    async def check_email(self, **kwargs) -> sh.UserRead | None:
        return await self.repository.get_one_or_none(**kwargs)

    async def check_and_create_user(
        self, id: str | uuid.UUID, user_data: sh.UserCreateWithID
    ) -> None:
        user = await self.get_user(id=id)
        if not user:
            await self.repository.create(create_object=user_data)

    async def get_all_users(self) -> list[sh.UserRead] | None:
        return await self.repository.get_all()

    async def update_user(
        self,
        user_id: str | uuid.UUID,
        user_update: sh.UserUpdate,
    ) -> None:
        u_id = self.check_uuid(user_id)
        return await self.repository.update(update_object=user_update)

    async def delete_user(self, user_id: str | uuid.UUID) -> None:
        u_id = self.check_uuid(user_id)
        cur_user = await self.get_user(id=user_id)
        if cur_user is None:
            logger.error("User not found")
            raise RecordNotFound(detail="User not found")
        return await self.repository.delete(id=u_id)

    def check_uuid(self, uuid_str: str | uuid.UUID) -> uuid.UUID:
        if isinstance(uuid_str, uuid.UUID):
            return uuid_str
        try:
            user_id = uuid.UUID(uuid_str)
            return user_id
        except ValueError:
            logger.error("Invalid UUID format for user_id: %s", uuid_str)
            raise
