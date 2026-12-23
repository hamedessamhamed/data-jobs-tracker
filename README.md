# Data Jobs Tracker

A pipeline that collects remote data job postings, cleans them with PySpark, loads them into
PostgreSQL and reports the most requested skills.

```
Jobicy / RemoteOK API -> ingest -> raw JSON + JSONL -> transform (PySpark) -> Parquet -> load -> PostgreSQL -> report (SQL)
```

## Requirements

- Python 3.10 to 3.12
- Java 11 or 17
- A running PostgreSQL server
- On Windows: Spark also needs `winutils.exe` and `HADOOP_HOME` to write files, or use WSL

## Usage

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
createdb -E UTF8 jobsdb            # or create it in pgAdmin
cp .env.example .env               # set your user and password

python -m jobs_tracker.run                     # all four stages
python -m jobs_tracker.run --source remoteok   # another source
python -m jobs_tracker.run --skip-ingest       # saved data, no network
```

Each stage also runs on its own: `python -m jobs_tracker.ingest` (or `transform` / `load` / `report`).

## Stages

| Stage | File | What it does |
|---|---|---|
| Ingest | `ingest.py` + `sources/` | Saves raw responses and normalizes postings |
| Transform | `transform.py` + `skills.py` | Cleans HTML, deduplicates, extracts skills |
| Load | `load.py` + `sql/01_schema.sql` | Upserts `jobs` and `job_skills`, logs `pipeline_runs` |
| Report | `report.py` + `sql/reports/` | Prints reports and saves them to `reports/` |

Columns are described in `docs/DATA_DICTIONARY.md`.

## Design decisions

- Raw data is kept unchanged, so it can be reprocessed without fetching again.
- Deduplication is deterministic: latest version of a posting; for the same title and company under a new id, the oldest is kept.
- Upsert, not insert: running twice does not duplicate rows.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## Extending

- New report: a `.sql` file in `sql/reports/` starting with `-- report: Title`.
- New skill: one line in `skills.py`.
- New source: a class inheriting from `BaseSource`, registered in `sources/__init__.py`.

## Known limitations

- Regex skill extraction can miss synonyms or catch passing mentions.
- Salary is stored as text (with currency and period), not as numbers.

## Data sources

[Jobicy](https://jobicy.com) and [RemoteOK](https://remoteok.com). The data belongs to them; keep the links if you publish the project.
