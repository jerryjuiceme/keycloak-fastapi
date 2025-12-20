from dataclasses import dataclass
import logging
import uuid
from src.core.repositories import NoteRepository
from src.exceptions import NoteNotPermittedError, RecordNotFound
from src.core import schemas as sh

logger = logging.getLogger(__name__)


@dataclass
class NoteService:
    repository: NoteRepository

    async def add_note(self, title: str, content: str, user_id: str):
        u_id = self.check_uuid(user_id)
        return await self.repository.create(
            sh.AddNoteWithUser(title=title, content=content, user_id=u_id)
        )

    async def get_note(self, id: str | uuid.UUID) -> sh.NoteRead | None:
        n_id = self.check_uuid(id)
        return await self.repository.get_by_id(id=n_id)

    async def find_all(self, user_id: str) -> list[sh.NoteRead] | None:
        u_id = self.check_uuid(user_id)
        return await self.repository.get_all(user_id=u_id)

    async def get_all(self) -> list[sh.NoteRead] | None:
        return await self.repository.get_all()

    async def update_note(
        self,
        user_id: str,
        notes_update: sh.NoteUpdate,
    ) -> None:
        u_id = self.check_uuid(user_id)
        note = await self.get_note(id=notes_update.id)
        if note is None:
            raise RecordNotFound(detail="Note not found")
        if note.user_id != u_id:
            raise NoteNotPermittedError(
                detail="You don't have permission to update this note"
            )

        return await self.repository.update(update_object=notes_update)

    async def delete_note(self, id: str, user_id: str) -> None:
        u_id = self.check_uuid(user_id)
        note = await self.get_note(id=id)
        if note is None:
            logger.error("Note not found")
            raise RecordNotFound(detail="Note not found")
        if note.user_id != u_id:
            raise NoteNotPermittedError(
                detail="You don't have permission to delete this note"
            )
        await self.repository.delete(id=note.id)

    def check_uuid(self, uuid_str: str | uuid.UUID) -> uuid.UUID:
        if isinstance(uuid_str, uuid.UUID):
            return uuid_str
        try:
            user_id = uuid.UUID(uuid_str)
            return user_id
        except ValueError:
            logger.error("Invalid UUID format for user_id: %s", uuid_str)
            raise
