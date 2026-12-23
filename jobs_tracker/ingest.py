"""Stage 1, Ingest: fetch postings from the source and store them.

Two things happen here:
1. The raw response is saved to data/raw/ingest_date=YYYY-MM-DD/
   (the raw zone: if the source changes its format, you still have the originals).
2. The same postings, normalized, are written as one JSON line per job to data/normalized/...

Usage:
    python -m jobs_tracker.ingest                 # default source (jobicy)
    python -m jobs_tracker.ingest --source remoteok
    SOURCE=remoteok MAX_PAGES=2 python -m jobs_tracker.ingest
"""
from __future__ import annotations

import argparse
import json
import logging
from datetime import datetime, timezone

from . import config
from .sources import get_source

log = logging.getLogger("jobs_tracker.ingest")


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
        datefmt="%H:%M:%S",
    )


def run(source_name: str, max_pages: int, page_size: int) -> int:
    source = get_source(source_name)

    today = datetime.now(timezone.utc).date().isoformat()
    raw_dir = config.RAW_DIR / f"ingest_date={today}"
    normalized_dir = config.NORMALIZED_DIR / f"ingest_date={today}"
    raw_dir.mkdir(parents=True, exist_ok=True)
    normalized_dir.mkdir(parents=True, exist_ok=True)

    log.info("Fetching from source: %s", source_name)
    pages = source.fetch(max_pages=max_pages, page_size=page_size)

    ingested_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    unique: dict[str, dict] = {}
    for page in pages:
        raw_path = raw_dir / f"{source.name}_page{page.number}.json"
        raw_path.write_text(page.payload_text, encoding="utf-8")
        log.info("Raw response saved: %s", raw_path.relative_to(config.ROOT_DIR))

        for record in page.records:
            if not record["external_id"] or not record["title"]:
                continue  # skip incomplete records
            record["_ingested_at"] = ingested_at
            record["_page"] = page.number
            unique[record["external_id"]] = record  # same job twice = one copy

    normalized_path = normalized_dir / f"{source.name}.jsonl"
    with normalized_path.open("w", encoding="utf-8") as handle:
        for record in unique.values():
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    log.info(
        "Done: %s postings from %s pages, %s jobs after removing duplicates in this fetch",
        len(unique), len(pages), len(unique),
    )
    log.info("Normalized file: %s", normalized_path.relative_to(config.ROOT_DIR))
    return len(unique)


def main() -> None:
    setup_logging()
    parser = argparse.ArgumentParser(description="Fetch and store data job postings")
    parser.add_argument("--source", default=config.SOURCE, help="source name (jobicy or remoteok)")
    parser.add_argument("--max-pages", type=int, default=config.MAX_PAGES)
    parser.add_argument("--page-size", type=int, default=config.PAGE_SIZE)
    args = parser.parse_args()

    count = run(args.source, args.max_pages, args.page_size)
    if count == 0:
        raise SystemExit("No jobs fetched. Check the log above: the source may have changed or the network is down.")


if __name__ == "__main__":
    main()
