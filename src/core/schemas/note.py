from pydantic import BaseModel
from src.core.schemas.base import CreateBaseModel, UpdateBaseModel

from datetime import datetime
import uuid


class NoteCreate(CreateBaseModel):
    title: str
    content: str




class NoteRead(BaseModel):
    id: uuid.UUID
    title: str | None
    content: str | None
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class AddNoteWithUser(NoteCreate):
    user_id: uuid.UUID

class NoteUpdate(UpdateBaseModel):
    user_id: uuid.UUID
    title: str | None = None
    content: str | None = None
