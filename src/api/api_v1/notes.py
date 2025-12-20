from fastapi import APIRouter
import logging

from src.core.services import NoteServiceDep
from .dependencies import CurrentUserDep
from src.core.schemas.note import NoteCreate, NoteUpdate

router = APIRouter(prefix="/notes", tags=["notes"])

logger = logging.getLogger(__name__)


@router.post("")
async def add_note(
    note: NoteCreate,
    service: NoteServiceDep,
    user: CurrentUserDep,
):
    await service.add_note(user_id=user["sub"], **note.model_dump())

    return {"status": "ok", "message": "Note added successfully", "note": note}


@router.get("")
async def get_notes(
    service: NoteServiceDep,
    user: CurrentUserDep,
):
    notes = await service.find_all(user_id=user["sub"])
    # notes = await service.get_all()
    return {"status": "ok", "notes": notes}


@router.delete("/{note_id}")
async def delete_note(
    note_id: str,
    service: NoteServiceDep,
    user: CurrentUserDep,
):
    await service.delete_note(id=note_id, user_id=user["sub"])
    return {"status": "ok", "message": "Заметка успешно удалена"}


@router.put("/{note_id}")
async def update_note(
    note_id: str,
    note: NoteCreate,
    service: NoteServiceDep,
    user: CurrentUserDep,
):
    new_note = NoteCreate.model_dump(note)
    new_note["user_id"] = user["sub"]
    new_note["id"] = note_id
    new_note = NoteUpdate.model_validate(new_note)
    await service.update_note(user_id=user["sub"], notes_update=new_note)
    return {"status": "ok", "message": "Заметка успешно обновлена", "note": note}
