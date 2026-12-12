import pytest
from pydantic import ValidationError

from app.config import Settings


def test_environment_variable_overrides_default(monkeypatch):
    monkeypatch.setenv("POLL_INTERVAL_SECONDS", "45")

    assert Settings(_env_file=None).poll_interval_seconds == 45


def test_too_small_interval_is_rejected(monkeypatch):
    monkeypatch.setenv("POLL_INTERVAL_SECONDS", "1")

    with pytest.raises(ValidationError):
        Settings(_env_file=None)
