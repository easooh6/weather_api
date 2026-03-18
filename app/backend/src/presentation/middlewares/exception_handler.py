import logging

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from src.domain.exceptions import (
    GeoNotFoundException,
    InvalidDataException,
    RecordAlreadyExists,
    RecordNotFound,
    WeatherAPIClientException,
    WeatherAPITimeoutException,
)
from src.domain.exceptions.base import AppException

logger = logging.getLogger("app")


def _json_error(status_code: int, message: str) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"message": message})


def setup_exception_handler(app: FastAPI) -> None:
    @app.exception_handler(InvalidDataException)
    async def invalid_data_exception_handler(
        request: Request, exc: InvalidDataException
    ):
        logger.warning(
            "Invalid data: %s | URL: %s %s",
            str(exc),
            request.method,
            request.url,
        )
        return _json_error(status.HTTP_400_BAD_REQUEST, str(exc))

    @app.exception_handler(GeoNotFoundException)
    async def geo_not_found_exception_handler(
        request: Request, exc: GeoNotFoundException
    ):
        logger.warning(
            "Geo not found: %s | URL: %s %s",
            str(exc),
            request.method,
            request.url,
        )
        return _json_error(status.HTTP_404_NOT_FOUND, "Location not found")

    @app.exception_handler(RecordNotFound)
    async def record_not_found_exception_handler(request: Request, exc: RecordNotFound):
        logger.warning(
            "Record not found: %s | URL: %s %s",
            str(exc),
            request.method,
            request.url,
        )
        message = str(exc) or "Record not found in database"
        return _json_error(status.HTTP_404_NOT_FOUND, message)

    @app.exception_handler(RecordAlreadyExists)
    async def record_already_exists_exception_handler(
        request: Request, exc: RecordAlreadyExists
    ):
        logger.warning(
            "Record already exists: %s | URL: %s %s",
            str(exc),
            request.method,
            request.url,
        )
        return _json_error(status.HTTP_409_CONFLICT, str(exc))

    @app.exception_handler(WeatherAPITimeoutException)
    async def weather_api_timeout_exception_handler(
        request: Request, exc: WeatherAPITimeoutException
    ):
        logger.error(
            "Weather API timeout: %s | URL: %s %s",
            str(exc),
            request.method,
            request.url,
        )
        return _json_error(status.HTTP_504_GATEWAY_TIMEOUT, str(exc))

    @app.exception_handler(WeatherAPIClientException)
    async def weather_api_client_exception_handler(
        request: Request, exc: WeatherAPIClientException
    ):
        logger.error(
            "Weather API client error: %s | URL: %s %s",
            str(exc),
            request.method,
            request.url,
        )
        return _json_error(status.HTTP_502_BAD_GATEWAY, str(exc))

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        logger.error(
            "App exception: %s | URL: %s %s",
            str(exc),
            request.method,
            request.url,
        )
        return _json_error(status.HTTP_400_BAD_REQUEST, str(exc))

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        logger.error(
            "Unhandled exception: %s | URL: %s %s",
            str(exc),
            request.method,
            request.url,
            exc_info=True,
        )
        return _json_error(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "An unexpected error occurred",
        )
