from src.domain.exceptions.base import AppException


class WeatherAPIException(AppException):
    pass


class GeoNotFoundException(WeatherAPIException):
    pass


class WeatherAPIClientException(WeatherAPIException):
    pass


class WeatherAPITimeoutException(WeatherAPIException):
    pass


class InvalidDataException(WeatherAPIException):
    pass
