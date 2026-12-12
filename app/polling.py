import logging
from collections.abc import Callable

from pydantic import ValidationError
from sqlalchemy import Engine

from app import vietful
from app.config import settings
from app.ingestion import ingest_product

logger = logging.getLogger(__name__)


def poll_once(
    engine: Engine,
    fetch: Callable[[str], list[dict]] = vietful.fetch_products,
) -> dict[str, int]:
    counts = {"NEW": 0, "UPDATED": 0, "UNCHANGED": 0, "FAILED": 0}

    for raw in fetch(settings.source_base_url):
        try:
            payload = vietful.to_payload(raw)
        except ValidationError as exc:
            logger.warning("Skipped an invalid source product: %s", exc)
            counts["FAILED"] += 1
            continue
        counts[ingest_product(engine, payload, "polling").status] += 1

    return counts
