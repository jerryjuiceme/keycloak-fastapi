from dataclasses import dataclass
import logging
from typing import TYPE_CHECKING, Annotated, Literal
import uuid
from src.core.repositories import NoteRepository, UserRepository
from fastapi import Depends
from src.exceptions import RecordNotFound, UseCaseBaseError, NoteServiceError  # type: ignore
from sqlalchemy.exc import DatabaseError
from src.core import schemas

logger = logging.getLogger(__name__)


@dataclass
class UserService:
    repository: UserRepository

    async def get_user(self, id: uuid.UUID) -> schemas.UserRead | None:
        return await self.repository.get_by_id(id=id)

    async def check_and_create_user(
        self, id: uuid.UUID, user_data: schemas.UserCreate
    ) -> None:
        user = await self.get_user(id=id)
        if not user:
            await self.repository.create(create_object=user_data)
