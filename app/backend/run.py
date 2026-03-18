import uvicorn
from src.infrastructure.settings.settings import settings

if __name__ == "__main__":

    uvicorn.run(
        "main:app",
        host=settings.app.APP_HOST,
        port=settings.app.APP_PORT,
        reload=settings.app.APP_RELOAD,
        log_level=settings.app.APP_LOG_LEVEL,
    )
