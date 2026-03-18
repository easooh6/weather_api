import logging
import asyncio

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from src.infrastructure.http.client import get_http_client
from src.presentation.di.db import get_db_session
from src.presentation.di.uow.uow import get_uow
from src.presentation.di.weather.weather_http import get_weather_client
from src.presentation.di.weather.weather_repo import get_weather_repo
from src.presentation.di.weather.weather_service import get_weather_service

logger = logging.getLogger("scheduler")
scheduler = AsyncIOScheduler()


async def refresh_weather_records_job(
    batch_size: int = 100,
    request_delay_seconds: float = 0.3,
    batch_pause_seconds: float = 1.0,
) -> None:
    http_client = get_http_client()
    weather_client = get_weather_client(http_client=http_client)

    offset = 0
    total_scanned = 0
    total_updated = 0
    total_failed = 0

    while True:
        try:
            async for session in get_db_session():
                weather_repo = get_weather_repo(client=session)
                async for uow in get_uow(session=session, weather=weather_repo):
                    service = get_weather_service(
                        uow_alchemy=uow,
                        weather_client=weather_client,
                    )
                    scanned, updated, failed = await service.refresh_weather_batch(
                        limit=batch_size,
                        offset=offset,
                        request_delay_seconds=request_delay_seconds,
                    )
                    break
                break
        except Exception:
            logger.exception("Weather refresh batch failed at offset=%s", offset)
            raise

        if scanned == 0:
            break

        total_scanned += scanned
        total_updated += updated
        total_failed += failed
        offset += scanned

        if scanned < batch_size:
            break

        if batch_pause_seconds > 0:
            await asyncio.sleep(batch_pause_seconds)

    logger.info(
        "Weather refresh completed: scanned=%s updated=%s failed=%s",
        total_scanned,
        total_updated,
        total_failed,
    )


def start_scheduler(
    batch_size: int = 100,
    hours: int = 2,
    request_delay_seconds: float = 0.3,
    batch_pause_seconds: float = 1.0,
) -> None:
    if scheduler.running:
        return

    scheduler.add_job(
        refresh_weather_records_job,
        trigger=IntervalTrigger(hours=hours),
        kwargs={
            "batch_size": batch_size,
            "request_delay_seconds": request_delay_seconds,
            "batch_pause_seconds": batch_pause_seconds,
        },
        id="refresh_weather_records",
        name="refresh_weather_records",
        replace_existing=True,
        coalesce=True,
        max_instances=1,
    )
    scheduler.start()
    logger.info(
        "Scheduler started: every %s hours," \
        " batch_size=%s, request_delay=%ss, batch_pause=%ss",
        hours,
        batch_size,
        request_delay_seconds,
        batch_pause_seconds,
    )


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler stopped")
