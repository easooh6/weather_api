from src.infrastructure.http.client import get_http_client as get_http
from aiohttp import ClientSession


def get_http_client() -> ClientSession:
    client = get_http()
    return client
