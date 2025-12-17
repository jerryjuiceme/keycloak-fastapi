from src.core.schemas.base import CreateBaseModel, UpdateBaseModel

from datetime import datetime
from typing import Literal
import uuid

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    FileUrl,
    HttpUrl,
    Json,
    field_serializer,
)


class NoteCreate(CreateBaseModel):
    title: str
    content: str


class NoteUpdate(UpdateBaseModel):
    user_id: uuid.UUID
    title: str | None = None
    content: str | None = None


class NoteRead(NoteCreate):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class AddNoteWithUser(NoteCreate):
    user_id: uuid.UUID
