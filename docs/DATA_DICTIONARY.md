# Data Dictionary

## Table `jobs`

One row per job. Primary key `job_key` = `source:external_id`.

| Column | Type | Meaning |
|---|---|---|
| job_key | text | e.g. `jobicy:170396`, prevents duplicate jobs |
| source | text | Source that provided the job |
| external_id | text | Posting id at the source |
| title | text | Job title as published |
| title_norm | text | Lowercased title |
| company | text | Company |
| company_norm | text | Lowercased company |
| category | text | Source category |
| job_type | text | Job type |
| location | text | Location, possibly several separated by commas |
| salary | text | Salary if published, otherwise empty |
| publication_date | date | Publish date |
| first_seen_date | date | First day the pipeline saw the job |
| url | text | Original posting link |
| description_clean | text | Description without HTML |
| updated_at | timestamptz | Last update time |

## Table `job_skills`

| Column | Meaning |
|---|---|
| job_key | The job |
| skill | Skill name from `jobs_tracker/skills.py` |

Primary key (job_key, skill): a job counts once per skill.

## Table `pipeline_runs`

One row per run: time, sources, raw jobs, clean jobs, skill rows and status.

## Storage zones

| Path | Content |
|---|---|
| `data/raw/ingest_date=YYYY-MM-DD/` | Raw source responses |
| `data/normalized/ingest_date=YYYY-MM-DD/` | One JSON line per job, unified shape |
| `data/processed/jobs/` | Cleaned parquet with each job's skills |
| `data/processed/job_skills/` | Parquet, one row per (job, skill) |
| `reports/report_*.md` | A copy of each report |
