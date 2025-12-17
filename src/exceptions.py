from fastapi import HTTPException


class RecordNotFound(Exception):
    """
    Error raised when a record is not found.
    """

    def __init__(self, detail: str, *args: object) -> None:
        super().__init__(*args)
        self.detail = detail


class UseCaseBaseError(Exception):
    """Base class for use case errors"""

    def __init__(self, detail: str, *args: object) -> None:
        super().__init__(*args)
        self.detail = detail


class NoteServiceError(UseCaseBaseError): ...


class UserServiceError(UseCaseBaseError): ...
