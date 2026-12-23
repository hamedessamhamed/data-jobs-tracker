"""Stage 3, Load: from parquet into PostgreSQL.

- Creates the tables if they do not exist (sql/01_schema.sql)
- Upserts: existing jobs are updated, new jobs are inserted
  (first_seen_date keeps the first day the job was seen, so "new jobs" stays accurate)
- Records every run in the pipeline_runs table

Usage:
    python -m jobs_tracker.load
"""
from __future__ import annotations

import logging
import math

import pandas as pd
from psycopg2.extras import execute_values

from . import config
from .db import connect, describe_target

log = logging.getLogger("jobs_tracker.load")

JOBS_COLUMNS = [
    "job_key", "source", "external_id", "title", "title_norm", "company", "company_norm",
    "category", "job_type", "location", "salary", "publication_date", "first_seen_date",
    "url", "description_clean",
]

UPSERT_JOBS = """
insert into jobs ({columns}) values %s
on conflict (job_key) do update set
    title             = excluded.title,
    title_norm        = excluded.title_norm,
    company           = excluded.company,
    company_norm      = excluded.company_norm,
    category          = excluded.category,
    job_type          = excluded.job_type,
    location          = excluded.location,
    salary            = excluded.salary,
    publication_date  = excluded.publication_date,
    url               = excluded.url,
    description_clean = excluded.description_clean,
    updated_at        = now()
""".format(columns=", ".join(JOBS_COLUMNS))


def clean_value(value):
    """pandas uses NaN for empty values, which Postgres should not receive: convert to None."""
    if value is None or value is pd.NaT:
        return None
    if isinstance(value, float) and math.isnan(value):
        return None
    return value


def raw_stats() -> tuple[str, int]:
    """Source names and number of raw lines before deduplication."""
    files = list(config.NORMALIZED_DIR.glob("ingest_date=*/*.jsonl"))
    lines = 0
    for path in files:
        with path.open(encoding="utf-8") as handle:
            lines += sum(1 for line in handle if line.strip())
    return ",".join(sorted({path.stem for path in files})) or "unknown", lines


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s", datefmt="%H:%M:%S")

    jobs_path = config.PROCESSED_DIR / "jobs"
    skills_path = config.PROCESSED_DIR / "job_skills"
    if not jobs_path.exists():
        raise SystemExit("No parquet in data/processed. Run python -m jobs_tracker.transform first.")

    jobs = pd.read_parquet(jobs_path)
    skills = pd.read_parquet(skills_path) if skills_path.exists() else pd.DataFrame(columns=["job_key", "skill"])

    log.info("Loading into %s", describe_target())
    conn = connect()
    try:
        with conn, conn.cursor() as cur:
            cur.execute((config.SQL_DIR / "01_schema.sql").read_text(encoding="utf-8"))

            job_rows = [tuple(clean_value(row[column]) for column in JOBS_COLUMNS) for _, row in jobs.iterrows()]
            execute_values(cur, UPSERT_JOBS, job_rows, page_size=200)

            keys = jobs["job_key"].tolist()
            if keys:
                # Delete these jobs' skills first, so changes to the skill dictionary leave nothing stale
                cur.execute("delete from job_skills where job_key = any(%s)", (keys,))

            skill_rows = [(row.job_key, row.skill) for row in skills.itertuples(index=False)]
            if skill_rows:
                execute_values(
                    cur,
                    "insert into job_skills (job_key, skill) values %s on conflict do nothing",
                    skill_rows,
                    page_size=500,
                )

            cur.execute(
                "insert into pipeline_runs (source, raw_jobs, clean_jobs, skills_rows, status) values (%s, %s, %s, %s, %s)",
                (
                    *raw_stats(),
                    int(len(jobs)),
                    int(len(skill_rows)),
                    "ok",
                ),
            )

            cur.execute("select count(*) from jobs")
            total_jobs = cur.fetchone()[0]
            cur.execute("select count(*) from jobs where first_seen_date = current_date")
            new_today = cur.fetchone()[0]
            cur.execute("select count(*) from job_skills")
            total_skills = cur.fetchone()[0]
    finally:
        conn.close()

    log.info("Loaded %s jobs and %s skill rows", len(jobs), len(skill_rows))
    log.info("Total jobs in database: %s (new today: %s) | skill rows: %s", total_jobs, new_today, total_skills)


if __name__ == "__main__":
    main()
