from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from src.api.api_v1.dependencies import CurrentUserDep, get_current_user

router = APIRouter()

templates = Jinja2Templates(directory="src/templates")


@router.get("/", response_class=HTMLResponse, dependencies=[Depends(get_current_user)])
async def index(request: Request):
    return RedirectResponse(url="/protected")


@router.get("/protected", response_class=HTMLResponse)
async def protected_page(request: Request, user: CurrentUserDep):
    return templates.TemplateResponse("index.html", {"request": request, "user": user})
