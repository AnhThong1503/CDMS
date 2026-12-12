from app.config import settings
from app.scheduler import create_scheduler


def test_poll_job_is_registered():
    job = create_scheduler().get_job("poll-source")

    assert job is not None
    assert job.trigger.interval.total_seconds() == settings.poll_interval_seconds
