from fastapi import Depends
from src.core.db import get_db_request, get_db_async
from typing import TYPE_CHECKING, Annotated, Literal
from src.core.repositories import NoteRepository, UserRepository

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession


async def get_note_repository(
    session: Annotated["AsyncSession", Depends(get_db_async)],
) -> NoteRepository:
    return NoteRepository(session=session)


async def get_user_repository(
    session: Annotated["AsyncSession", Depends(get_db_async)],
) -> UserRepository:
    return UserRepository(session=session)


NoteRepositoryDep = Annotated[NoteRepository, Depends(get_note_repository)]
UserRepositoryDep = Annotated[UserRepository, Depends(get_user_repository)]
