from aiohttp import ClientSession, ClientTimeout

_http_client: ClientSession | None = None


async def init_http_client():

    global _http_client
    if _http_client is None:
        _http_client = ClientSession(timeout=ClientTimeout(total=10))


async def close_http_client():
    global _http_client

    if _http_client:
        await _http_client.close()
        _http_client = None


def get_http_client() -> ClientSession:

    if _http_client is None:
        raise RuntimeError("Http client is not initialized.")
    return _http_client
