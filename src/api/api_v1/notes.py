from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import EmailStr
import logging
from typing import Annotated
import uuid

router = APIRouter(prefix="/notes", tags=["notes"])

logger = logging.getLogger(__name__)


