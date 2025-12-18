from typing import TYPE_CHECKING
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.db import Base
from src.core.models.mixins import TimestampMixin, UUIDIdPkMixin

if TYPE_CHECKING:
    from . import User


class Note(UUIDIdPkMixin, Base, TimestampMixin):
    __tablename__ = "notes"
    

    title: Mapped[str]
    content: Mapped[str]
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"))

    user: Mapped["User"] = relationship(back_populates="notes")
