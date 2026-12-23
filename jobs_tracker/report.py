"""Stage 4, Report: run every SQL file in sql/reports and print the results.

To add a report, put a .sql file in sql/reports with this first line:
    -- report: Report title
No Python changes needed.

Usage:
    python -m jobs_tracker.report
"""
from __future__ import annotations

import logging
from datetime import datetime

from . import config
from .db import connect

log = logging.getLogger("jobs_tracker.report")


def read_title(sql_text: str, fallback: str) -> str:
    for line in sql_text.splitlines():
        stripped = line.strip()
        if stripped.lower().startswith("-- report:"):
            return stripped.split(":", 1)[1].strip()
        if stripped and not stripped.startswith("--"):
            break
    return fallback


def render_table(columns: list[str], rows: list[tuple]) -> str:
    widths = []
    for index, column in enumerate(columns):
        width = len(str(column))
        for row in rows:
            width = max(width, len(str(row[index])))
        widths.append(min(width, 50))

    def line(values) -> str:
        return " | ".join(str(value)[: widths[i]].ljust(widths[i]) for i, value in enumerate(values))

    separator = "-+-".join("-" * width for width in widths)
    body = [line(columns), separator] + [line(row) for row in rows]
    return "\n".join(body)


def to_markdown(columns: list[str], rows: list[tuple]) -> str:
    header = "| " + " | ".join(columns) + " |"
    divider = "|" + "|".join("---" for _ in columns) + "|"
    body = ["| " + " | ".join(str(value) for value in row) + " |" for row in rows]
    return "\n".join([header, divider] + body)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s", datefmt="%H:%M:%S")

    report_files = sorted((config.SQL_DIR / "reports").glob("*.sql"))
    if not report_files:
        raise SystemExit("No SQL files in sql/reports")

    generated_at = datetime.now()
    markdown = [f"# Data Jobs Tracker Report: {generated_at:%Y-%m-%d %H:%M}", ""]

    conn = connect()
    try:
        for path in report_files:
            sql_text = path.read_text(encoding="utf-8")
            title = read_title(sql_text, path.stem)

            with conn.cursor() as cur:
                cur.execute(sql_text)
                columns = [description[0] for description in cur.description]
                rows = cur.fetchall()

            print("")
            print(f"== {title} ==")
            print(render_table(columns, rows) if rows else "(no results)")
            markdown += [f"## {title}", "", to_markdown(columns, rows) if rows else "_No results_", ""]
    finally:
        conn.close()

    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    output = config.REPORTS_DIR / f"report_{generated_at:%Y-%m-%d_%H%M}.md"
    markdown.append("---")
    markdown.append("Data sources: Jobicy (https://jobicy.com) and RemoteOK (https://remoteok.com).")
    output.write_text("\n".join(markdown), encoding="utf-8")
    print("")
    log.info("Report also saved to: %s", output.relative_to(config.ROOT_DIR))


if __name__ == "__main__":
    main()
