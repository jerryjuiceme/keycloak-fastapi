from collections.abc import Awaitable, Callable
import logging

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from src.config import settings
from src.core.db import async_session_factory


logger = logging.getLogger(__name__)


type CallNext = Callable[[Request], Awaitable[Response]]


async def db_session_middleware(
    request: Request,
    call_next: CallNext,
) -> Response:
    try:
        session = async_session_factory()
        request.state.db = session
        response = await call_next(request)
    except Exception as e:
        raise e from None
    finally:
        # await session.close()
        await request.state.db.close()
    return response


def register_middlewares(app: FastAPI) -> None:

    app.middleware("http")(db_session_middleware)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=[
            "GET",
            "POST",
            "OPTIONS",
            "DELETE",
            "PATCH",
            "PUT",
        ],
        allow_headers=[
            "Content-Type",
            "Set-Cookie",
            "Access-Control-Allow-Headers",
            "Access-Control-Allow-Origin",
            "Authorization",
        ],
    )
