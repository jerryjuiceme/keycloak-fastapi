from fastapi import HTTPException, status


class RecordNotFound(Exception):
    """
    Error raised when a record is not found.
    """

    def __init__(self, detail: str, *args: object) -> None:
        super().__init__(*args)
        self.detail = detail


class NotesServiceException(HTTPException):
    status_code = 500
    detail = ""

    def __init__(self):
        super().__init__(status_code=self.status_code, detail=self.detail)


class UserAlreadyExistsException(NotesServiceException):
    status_code = status.HTTP_409_CONFLICT
    detail = "Email already exisits"


class UseCaseBaseError(Exception):
    """Base class for use case errors"""

    def __init__(self, detail: str, *args: object) -> None:
        super().__init__(*args)
        self.detail = detail


class NoteServiceError(UseCaseBaseError): ...


class NoteNotPermittedError(UseCaseBaseError): ...


class UserServiceError(UseCaseBaseError): ...
