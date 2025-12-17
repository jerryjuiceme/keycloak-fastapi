from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import EmailStr
import logging
from typing import Annotated
import uuid

router = APIRouter(tags=["auth"])

logger = logging.getLogger(__name__)
