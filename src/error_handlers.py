import logging

from asyncpg.exceptions._base import InterfaceError
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import ValidationError
from sqlalchemy.exc import DatabaseError, OperationalError

from src.exceptions import (
    NoteNotPermittedError,
    RecordNotFound,
    UseCaseBaseError,
    UserAlreadyExistsException,
)
from src.config import settings

logger = logging.getLogger(__name__)


def register_errors_handlers(app: FastAPI) -> None:

    ############################
    ### Redirect auth errors ###
    ############################

    @app.exception_handler(HTTPException)
    async def auth_exception_handler(request: Request, exc: HTTPException):
        if exc.status_code == 401:
            return RedirectResponse(
                f"{settings.auth_url}"
                f"?client_id={settings.keycloak.client_id}"
                f"&response_type=code"
                f"&scope=openid"
                f"&redirect_uri={settings.redirect_uri}"
            )
        raise exc

    #######################
    ### Pydantic errors ###
    #######################

    @app.exception_handler(ValidationError)
    async def handle_pydantic_validation_error(
        request: Request,
        exc: ValidationError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "message": "Unhandled error",
                "error": exc.errors(),
            },
        )

    #######################
    ### Use case errors ###
    #######################
    @app.exception_handler(NoteNotPermittedError)
    async def handle_not_permitted_error(
        request: Request,
        exc: NoteNotPermittedError,
    ) -> JSONResponse:
        logger.error("Permitted error: %s", exc.detail, exc_info=exc)
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={
                "message": "You do not have permission to perform this action.",
                "detail": exc.detail,
            },
        )

    #########################
    ### Connection errors ###
    #########################
    @app.exception_handler(DatabaseError)
    async def handle_db_error(
        request: Request,
        exc: DatabaseError,
    ) -> JSONResponse:
        logger.error(
            "Unhandled database error",
            exc_info=exc,
        )
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "message": "An unexpected error has occurred. "
                "Our admins are already working on it."
            },
        )

    @app.exception_handler(OperationalError)
    async def handle_operational_error(
        request: Request,
        exc: OperationalError,
    ) -> JSONResponse:
        logger.error(
            "Database connection failed",
            exc_info=exc,
        )
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "message": "Database is temporarily unavailable. Please try again later."
            },
        )

    @app.exception_handler(ConnectionRefusedError)
    async def handle_connection_refused_error(
        request: Request,
        exc: ConnectionRefusedError,
    ) -> JSONResponse:
        logger.error(
            "Connection refused — likely DB is down",
            exc_info=exc,
        )
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "message": "Cannot connect to database server.\\"
                " Please contact support or try again later."
            },
        )

    @app.exception_handler(InterfaceError)
    async def handle_asyncpg_error(
        request: Request,
        exc: InterfaceError,
    ) -> JSONResponse:
        logger.error(
            "Database connection failed",
            exc_info=exc,
        )
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "message": "Database is temporarily unavailable. Please try again later."
            },
        )

    @app.exception_handler(UserAlreadyExistsException)
    async def handle_user_already_exists(
        request: Request,
        exc: UserAlreadyExistsException,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "message": exc.detail,
            },
        )

    #########################
    ### Records not found ###
    #########################
    @app.exception_handler(RecordNotFound)
    async def handle_record_not_found_error(
        request: Request,
        exc: RecordNotFound,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "message": exc.detail,
            },
        )

    ########################
    ### Unhandled errors ###
    ########################
    @app.exception_handler(Exception)
    async def handle_unexpected_error(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        logger.exception("Unhandled internal server error")  # ← логируем весь traceback
        logger.error("Failed to get tokens", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "message": "An unexpected error has occurred. "
                "Our administrators have been notified.",
            },
        )
