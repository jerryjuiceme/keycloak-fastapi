from typing import TYPE_CHECKING

from src.core.repositories.base import BaseRepository
from src.core.schemas.user import UserRead, UserUpdate, UserCreate
from src.core.models.user import User

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession


class UserRepository(BaseRepository[User, UserRead, UserCreate, UserUpdate]):
    model = User
    read_schema = UserRead
    create_schema = UserCreate
    update_schema = UserUpdate

    def __init__(self, session: "AsyncSession") -> None:
        super().__init__(session)
