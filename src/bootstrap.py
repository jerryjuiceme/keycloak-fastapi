from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import httpx

from src.api import api_router as main_api_router
from src.config import settings
from src.core.db import dispose

from src.error_handlers import register_errors_handlers
from src.healthcheck import router as healthcheck_router
from src.loggers import set_logging
from src.middlewares import register_middlewares
from src.utils.string import name_to_snake
from src.pages.router import router as pages_router
from src.keycloak.client import KeycloakClient


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    set_logging()
    http_client = httpx.AsyncClient()
    # startup
    app.state.keycloak_client = KeycloakClient(http_client)
    yield
    # shutdown
    await http_client.aclose()
    await dispose()


def create_app() -> FastAPI:
    app = FastAPI(
        lifespan=lifespan,
        default_response_class=JSONResponse,
        title=name_to_snake(settings.project_name),
        docs_url="/docs",
        openapi_url="/docs.json",
        version=settings.version,
    )
    app.include_router(main_api_router)
    app.include_router(pages_router)
    app.include_router(healthcheck_router)
    app.mount("/static", StaticFiles(directory="src/static"), name="static")
    register_errors_handlers(app)
    register_middlewares(app)
    return app
