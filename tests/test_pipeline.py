import re

import pytest

from jobs_tracker.skills import SKILLS
from jobs_tracker.sources.jobicy import JobicySource
from jobs_tracker.transform import build_spark, deduplicate

PATTERNS = dict(SKILLS)


@pytest.mark.parametrize("skill,text,expected", [
    ("SQL", "strong sql skills", True),
    ("SQL", "we use mysql", False),
    ("Spark", "ideas that sparkle", False),
    ("Excel", "people who excel in teams", False),
    ("Excel", "tools you need to excel at work", False),
    ("Excel", "advanced excel and sql", True),
    ("Excel", "excel/google sheets", True),
])
def test_skill_patterns(skill, text, expected):
    assert bool(re.search(PATTERNS[skill], text)) is expected


def test_jobicy_salary():
    job = {"id": 1, "salaryMin": 40, "salaryMax": 50, "salaryCurrency": "USD", "salaryPeriod": "hourly"}
    assert JobicySource()._normalize(job)["salary"] == "40-50 USD hourly"


def test_deduplicate():
    spark = build_spark()
    rows = [
        ("s:1", "engineer", "acme", "2026-01-01", "old"),
        ("s:1", "engineer", "acme", "2026-01-02", "new"),
        ("s:2", "engineer", "acme", "2026-01-03", "repost"),
    ]
    df = spark.createDataFrame(rows, ["job_key", "title_norm", "company_norm", "first_seen_date", "location"])
    result = [row.asDict() for row in deduplicate(df).collect()]
    assert len(result) == 1
    assert result[0]["job_key"] == "s:1"
    assert result[0]["location"] == "new"
    assert result[0]["first_seen_date"] == "2026-01-01"
