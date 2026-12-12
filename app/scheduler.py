import logging

from apscheduler.schedulers.background import BackgroundScheduler

from app.config import settings
from app.db import engine
from app.polling import poll_once

logger = logging.getLogger(__name__)


def run_poll_job() -> None:
    logger.info("Poll finished: %s", poll_once(engine))


def create_scheduler() -> BackgroundScheduler:
    scheduler = BackgroundScheduler(timezone="UTC")
    scheduler.add_job(
        run_poll_job,
        "interval",
        seconds=settings.poll_interval_seconds,
        id="poll-source",
        max_instances=1,  # never run two polls at the same time
        coalesce=True,  # after a delay, run once instead of catching up
    )
    return scheduler
