"""PostgreSQL connection."""
from __future__ import annotations

import logging
import os
import time

import psycopg2

log = logging.getLogger(__name__)


def describe_target() -> str:
    return (
        f"{os.getenv('PGUSER', '?')}@{os.getenv('PGHOST', 'localhost')}:"
        f"{os.getenv('PGPORT', '5432')}/{os.getenv('PGDATABASE', '?')}"
    )


def connect(attempts: int = 12, delay_seconds: int = 3):
    """Connect to the database, retrying on failure.

    If Postgres is still starting up, wait a bit and try again.
    """
    last_error = None
    for attempt in range(1, attempts + 1):
        try:
            return psycopg2.connect(client_encoding="utf8")
        except psycopg2.OperationalError as exc:
            last_error = exc
            log.warning("Cannot reach %s yet (attempt %s/%s)", describe_target(), attempt, attempts)
            time.sleep(delay_seconds)
    raise RuntimeError(f"Could not connect to database {describe_target()}") from last_error
