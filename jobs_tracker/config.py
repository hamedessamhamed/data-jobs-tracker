"""Project settings.

Everything is read from environment variables, so the same code runs
on any machine without changes. A .env file is loaded automatically if present.
"""
from __future__ import annotations

import os
from pathlib import Path

# Project root: the folder that contains jobs_tracker/ and sql/
ROOT_DIR = Path(__file__).resolve().parent.parent

# Load .env (KEY=VALUE lines). Existing environment variables take priority.
_env_file = ROOT_DIR / ".env"
if _env_file.exists():
    for _line in _env_file.read_text(encoding="utf-8-sig").splitlines():
        if "=" in _line and not _line.lstrip().startswith("#"):
            _key, _value = _line.split("=", 1)
            os.environ.setdefault(_key.strip(), _value.strip())

DATA_DIR = Path(os.getenv("DATA_DIR", ROOT_DIR / "data"))
RAW_DIR = DATA_DIR / "raw"                 # raw responses exactly as received
NORMALIZED_DIR = DATA_DIR / "normalized"   # one JSON line per job, unified shape
PROCESSED_DIR = DATA_DIR / "processed"     # cleaned parquet
REPORTS_DIR = Path(os.getenv("REPORTS_DIR", ROOT_DIR / "reports"))
SQL_DIR = ROOT_DIR / "sql"

# Default source. Override without code changes: SOURCE=remoteok
SOURCE = os.getenv("SOURCE", "jobicy")
MAX_PAGES = int(os.getenv("MAX_PAGES", "5"))
PAGE_SIZE = int(os.getenv("PAGE_SIZE", "50"))

# Spark settings. Keep them small on low-memory machines.
SPARK_DRIVER_MEMORY = os.getenv("SPARK_DRIVER_MEMORY", "1g")
SPARK_SHUFFLE_PARTITIONS = os.getenv("SPARK_SHUFFLE_PARTITIONS", "4")

# Note: database credentials are not here. psycopg2 reads them itself from
# PGHOST / PGPORT / PGDATABASE / PGUSER / PGPASSWORD (standard Postgres names).
