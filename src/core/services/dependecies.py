from fastapi import Depends
from typing import Annotated
from .note import NoteService
from .user import UserService
from src.core.repositories import NoteRepositoryDep, UserRepositoryDep


async def get_note_service(note_repository: NoteRepositoryDep) -> NoteService:
    return NoteService(repository=note_repository)


async def get_user_service(user_repository: UserRepositoryDep) -> UserService:
    return UserService(repository=user_repository)


NoteServiceDep = Annotated[NoteService, Depends(get_note_service)]
UserServiceDep = Annotated[UserService, Depends(get_user_service)]
