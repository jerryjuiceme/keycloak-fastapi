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


class UserCreate(CreateBaseModel):
    email: EmailStr
    email_verified: bool = False
    name: str
    preferred_username: str | None = None
    given_name: str | None = None
    family_name: str | None = None
    # notes: list | None = None

    model_config = ConfigDict(from_attributes=True)


class IdMixin(UserCreate):
    id: uuid.UUID


class UserCreateWithID(UserCreate):
    id: uuid.UUID

    # model_config = ConfigDict(from_attributes=True)


class UserUpdate(UpdateBaseModel):
    id: uuid.UUID

    name: str | None = None
    preferred_username: str | None = None
    given_name: str | None = None
    family_name: str | None = None
    # notes: list | None = None


class UserRequestUpdate(BaseModel):
    name: str | None = None
    preferred_username: str | None = None
    given_name: str | None = None
    family_name: str | None = None
    # notes: list | None = None

    model_config = ConfigDict(from_attributes=True)


class UserRead(UserCreate):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
