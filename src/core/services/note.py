from dataclasses import dataclass
import logging
from typing import TYPE_CHECKING, Annotated, Literal
import uuid
from src.core.repositories import NoteRepository
from fastapi import Depends
from src.exceptions import RecordNotFound, UseCaseBaseError, NoteServiceError  # type: ignore
from sqlalchemy.exc import DatabaseError
from src.core import schemas

logger = logging.getLogger(__name__)


@dataclass
class NoteService:
    repository: NoteRepository

    async def add_note(self, title: str, content: str, user_id: uuid.UUID):
        return await self.repository.create(
            schemas.AddNoteWithUser(title=title, content=content, user_id=user_id)
        )

    async def get_note(self, id: uuid.UUID) -> schemas.NoteRead | None:
        return await self.repository.get_by_id(id=id)

    async def delete_note(self, id: uuid.UUID, user_id: uuid.UUID) -> None:
        note = await self.get_note(id=id)
        if note is None:
            logger.error("Note not found")
            raise RecordNotFound(detail="Note not found")
        if note.user_id != user_id:
            raise NoteServiceError(
                detail="You don't have permission to delete this note"
            )
        await self.repository.delete(id=id)

    async def find_all(self, user_id: uuid.UUID) -> list[schemas.NoteRead] | None:
        return await self.repository.get_all(user_id=user_id)

    async def update_note(
        self,
        user_id: uuid.UUID,
        notes_update: schemas.NoteUpdate,
    ) -> schemas.NoteRead | None:

        note = await self.get_note(id=notes_update.id)
        if note is None:
            raise RecordNotFound(detail="Note not found")
        if note.user_id != user_id:
            raise NoteServiceError(
                detail="You don't have permission to update this note"
            )

        return await self.repository.update(update_object=notes_update)
