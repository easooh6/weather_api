from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.presentation.routers.weather.weather import router
from contextlib import asynccontextmanager
from src.infrastructure.db.db import init_db, close_db
from src.infrastructure.http.client import init_http_client, close_http_client
from src.logger.logger import setup_logging
from src.presentation.middlewares.exception_handler import setup_exception_handler
from scheduler.apscheduler import start_scheduler, stop_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await init_http_client()

    setup_logging("app")
    setup_logging("db")
    setup_logging("scheduler")
    start_scheduler(batch_size=100, hours=2)
    yield
    stop_scheduler()
    await close_http_client()
    await close_db()


app = FastAPI(
    lifespan=lifespan,
    title="WeatherAPI",
    description="API for Weather api(tz)",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

setup_exception_handler(app)

app.include_router(router, prefix="/api/v1", tags=["Weather"])
