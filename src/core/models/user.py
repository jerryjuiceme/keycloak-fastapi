from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.db import Base
from src.core.models.mixins import TimestampMixin, UUIDIdPkMixin
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from . import Note


class User(UUIDIdPkMixin, Base, TimestampMixin):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(unique=True)
    email_verified: Mapped[bool]
    name: Mapped[str]
    preferred_username: Mapped[str]
    given_name: Mapped[str]
    family_name: Mapped[str]
    notes: Mapped[list["Note"]] = relationship(back_populates="user")
