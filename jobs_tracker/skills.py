"""Dictionary of skills searched for in posting text.

Each item is (skill name shown in reports, regex used to find it).

The regexes avoid false matches: "sql" does not match inside mysql or postgresql,
and "spark" does not match inside "sparkle". This is where the project's value is:
the better the dictionary, the more accurate the report.

Add more skills at the end of the list.
"""
from __future__ import annotations

# (skill, regex)
SKILLS: list[tuple[str, str]] = [
    ("Python", r"(?i)(?<![a-z])python(?![a-z])"),
    ("SQL", r"(?i)(?<![a-z])sql(?![a-z])"),
    ("PySpark", r"(?i)\bpyspark\b"),
    ("Spark", r"(?i)(?<![a-z])spark(?![a-z])"),
    ("Airflow", r"(?i)\bairflow\b"),
    ("dbt", r"(?i)(?<![a-z])dbt(?![a-z])"),
    ("Kafka", r"(?i)\bkafka\b"),
    ("ETL", r"(?i)(?<![a-z])etl(?![a-z])"),
    ("ELT", r"(?i)(?<![a-z])elt(?![a-z])"),
    ("Data Warehouse", r"(?i)data\s+warehouse"),
    ("Data Lake", r"(?i)data\s+lake"),
    ("Data Modeling", r"(?i)data\s+model(ing|l?ing)"),
    ("Data Quality", r"(?i)data\s+quality"),
    ("Docker", r"(?i)\bdocker\b"),
    ("Kubernetes", r"(?i)\b(kubernetes|k8s)\b"),
    ("PostgreSQL", r"(?i)\bpostgres(ql)?\b"),
    ("MySQL", r"(?i)\bmysql\b"),
    ("MongoDB", r"(?i)\bmongo(db)?\b"),
    ("Snowflake", r"(?i)\bsnowflake\b"),
    ("BigQuery", r"(?i)\bbig\s?query\b"),
    ("Redshift", r"(?i)\bredshift\b"),
    ("Databricks", r"(?i)\bdatabricks\b"),
    ("AWS", r"(?i)(?<![a-z])aws(?![a-z])"),
    ("Azure", r"(?i)\bazure\b"),
    ("GCP", r"(?i)(?<![a-z])gcp(?![a-z])|google\s+cloud"),
    ("Terraform", r"(?i)\bterraform\b"),
    ("Git", r"(?i)(?<![a-z])git(?![a-z])"),
    ("Linux", r"(?i)\blinux\b"),
    ("Java", r"(?i)(?<![a-z])java(?![a-z])"),
    ("Scala", r"(?i)\bscala\b"),
    ("pandas", r"(?i)\bpandas\b"),
    ("NumPy", r"(?i)\bnumpy\b"),
    ("Tableau", r"(?i)\btableau\b"),
    ("Power BI", r"(?i)power\s?bi\b"),
    ("Looker", r"(?i)\blooker\b"),
    # "excel" is also an English verb ("excel in ..."), so require context that implies the software
    ("Excel", r"(?i)\b(ms|microsoft|advanced|in|with|and|or)\s+excel\b(?!\s+(in|at)\b)|\bexcel(?=\s*(/|,|\)|spreadsheet|workbook|skills|-based))"),
    ("Machine Learning", r"(?i)machine\s+learning"),
    ("Deep Learning", r"(?i)deep\s+learning"),
    ("NLP", r"(?i)(?<![a-z])nlp(?![a-z])"),
    ("Statistics", r"(?i)\bstatistic(s|al)\b"),
    ("A/B Testing", r"(?i)a\s?/\s?b\s+test"),
    ("REST API", r"(?i)\brest(ful)?\s+api"),
    ("CI/CD", r"(?i)ci\s?/\s?cd"),
    ("Jenkins", r"(?i)\bjenkins\b"),
    ("GitHub Actions", r"(?i)github\s+actions"),
    ("Dashboarding", r"(?i)\b(visuali[sz]ation|dashboards?)\b"),
    ("Agile", r"(?i)\bagile\b"),
]
