from src.domain.exceptions.base import AppException


class DBExceptions(AppException):
    pass


class RecordAlreadyExists(DBExceptions):
    pass


class RecordNotFound(DBExceptions):
    pass
