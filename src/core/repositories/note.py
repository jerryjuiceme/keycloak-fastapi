from typing import TYPE_CHECKING, Literal
import uuid

from src.core.repositories.base import BaseRepository
from src.core.schemas.note import NoteCreate, NoteRead, NoteUpdate
from src.core.models.note import Note

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession


class NoteRepository(BaseRepository[Note, NoteRead, NoteCreate, NoteUpdate]):
    model = Note
    read_schema = NoteRead
    create_schema = NoteCreate
    update_schema = NoteUpdate

    def __init__(self, session: "AsyncSession") -> None:
        super().__init__(session)
