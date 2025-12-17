import logging

from asyncpg.exceptions._base import InterfaceError
from fastapi import FastAPI, Request, status
from fastapi.responses import ORJSONResponse
from pydantic import ValidationError
from sqlalchemy.exc import DatabaseError, OperationalError

from src.exceptions import RecordNotFound, UseCaseBaseError  # type: ignore


logger = logging.getLogger(__name__)


def register_errors_handlers(app: FastAPI) -> None:

    #######################
    ### Pydantic errors ###
    #######################

    @app.exception_handler(ValidationError)
    def handle_pydantic_validation_error(
        request: Request,
        exc: ValidationError,
    ) -> ORJSONResponse:
        return ORJSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "message": "Unhandled error",
                "error": exc.errors(),
            },
        )

    #######################
    ### Use case errors ###
    #######################

    @app.exception_handler(UseCaseBaseError)
    def handle_use_case_error(
        request: Request,
        exc: UseCaseBaseError,
    ) -> ORJSONResponse:
        logger.error("Unhandled use case error: %s", exc.detail, exc_info=exc)
        return ORJSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "message": "A server-side error occurred while processing your request.",
                "detail": exc.detail,
            },
        )

    #########################
    ### Connection errors ###
    #########################
    @app.exception_handler(DatabaseError)
    def handle_db_error(
        request: Request,
        exc: DatabaseError,
    ) -> ORJSONResponse:
        logger.error(
            "Unhandled database error",
            exc_info=exc,
        )
        return ORJSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "message": "An unexpected error has occurred. "
                "Our admins are already working on it."
            },
        )

    @app.exception_handler(OperationalError)
    def handle_operational_error(
        request: Request,
        exc: OperationalError,
    ) -> ORJSONResponse:
        logger.error(
            "Database connection failed",
            exc_info=exc,
        )
        return ORJSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "message": "Database is temporarily unavailable. Please try again later."
            },
        )

    @app.exception_handler(ConnectionRefusedError)
    def handle_connection_refused_error(
        request: Request,
        exc: ConnectionRefusedError,
    ) -> ORJSONResponse:
        logger.error(
            "Connection refused — likely DB is down",
            exc_info=exc,
        )
        return ORJSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "message": "Cannot connect to database server.\\"
                " Please contact support or try again later."
            },
        )

    @app.exception_handler(InterfaceError)
    def handle_asyncpg_error(
        request: Request,
        exc: InterfaceError,
    ) -> ORJSONResponse:
        logger.error(
            "Database connection failed",
            exc_info=exc,
        )
        return ORJSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "message": "Database is temporarily unavailable. Please try again later."
            },
        )

    #########################
    ### Records not found ###
    #########################
    @app.exception_handler(RecordNotFound)
    def handle_record_not_found_error(
        request: Request,
        exc: RecordNotFound,
    ) -> ORJSONResponse:
        return ORJSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "message": exc.detail,
            },
        )

    ########################
    ### Unhandled errors ###
    ########################
    @app.exception_handler(Exception)
    def handle_unexpected_error(
        request: Request,
        exc: Exception,
    ) -> ORJSONResponse:
        logger.exception("Unhandled internal server error")  # ← логируем весь traceback
        return ORJSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "message": "An unexpected error has occurred. "
                "Our administrators have been notified.",
            },
        )
