"""Stage 2, Transform: PySpark cleans, deduplicates and writes parquet.

The steps, in order, are all basic operations:
read → select → clean (regexp_replace / trim / cast) → deduplicate → write

Two parquet outputs:
- data/processed/jobs/         : each job once, with its list of skills
- data/processed/job_skills/   : one row per (job, skill), used by the reports

Usage:
    python -m jobs_tracker.transform
"""
from __future__ import annotations

import logging
import sys

from pyspark.sql import DataFrame, SparkSession, Window, functions as F

from . import config
from .skills import SKILLS

log = logging.getLogger("jobs_tracker.transform")


def build_spark() -> SparkSession:
    return (
        SparkSession.builder.appName("data-jobs-tracker")
        .config("spark.driver.memory", config.SPARK_DRIVER_MEMORY)
        .config("spark.sql.shuffle.partitions", config.SPARK_SHUFFLE_PARTITIONS)
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )


def clean_html(column: str):
    """Descriptions are HTML: strip tags and extra whitespace before searching for skills."""
    without_tags = F.regexp_replace(F.col(column), "<[^>]+>", " ")
    return F.trim(F.regexp_replace(without_tags, "\\s+", " "))


def deduplicate(jobs: DataFrame) -> DataFrame:
    """Deduplicate with fixed rules so results do not change between runs.

    1) Same job_key on several days: keep the latest version; first_seen_date = first day seen.
    2) Same title and company under a new id: keep the oldest so its database key stays stable.
    """
    same_job = Window.partitionBy("job_key")
    latest = same_job.orderBy(F.col("first_seen_date").desc())
    jobs = (
        jobs.withColumn("first_day", F.min("first_seen_date").over(same_job))
        .withColumn("rank", F.row_number().over(latest))
        .filter("rank = 1")
        .withColumn("first_seen_date", F.col("first_day"))
    )
    same_post = Window.partitionBy("title_norm", "company_norm").orderBy("first_seen_date", "job_key")
    return jobs.withColumn("rank", F.row_number().over(same_post)).filter("rank = 1").drop("rank", "first_day")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s", datefmt="%H:%M:%S")

    if not config.NORMALIZED_DIR.exists() or not any(config.NORMALIZED_DIR.iterdir()):
        raise SystemExit("No data in data/normalized. Run python -m jobs_tracker.ingest first.")

    spark = build_spark()
    spark.sparkContext.setLogLevel("ERROR")

    # All ingest_date=... folders are read together and ingest_date becomes a column
    raw = spark.read.json(str(config.NORMALIZED_DIR))
    if "ingest_date" not in raw.columns:
        raise SystemExit("Missing ingest_date column. Folders must be named ingest_date=YYYY-MM-DD")

    jobs = (
        raw.select(
            F.concat_ws(":", F.col("source"), F.col("external_id")).alias("job_key"),
            F.col("source"),
            F.col("external_id"),
            F.trim(F.col("title")).alias("title"),
            F.lower(F.trim(F.col("title"))).alias("title_norm"),
            F.trim(F.col("company")).alias("company"),
            F.lower(F.trim(F.col("company"))).alias("company_norm"),
            F.trim(F.col("category")).alias("category"),
            F.trim(F.col("job_type")).alias("job_type"),
            F.trim(F.col("location")).alias("location"),
            F.trim(F.col("salary")).alias("salary"),
            F.to_date(F.col("publication_date").cast("timestamp")).alias("publication_date"),
            F.col("ingest_date").alias("first_seen_date"),
            F.trim(F.col("url")).alias("url"),
            clean_html("description").alias("description_clean"),
        )
        # Cleaning: rows without a title or posting id are useless in reports
        .filter(F.col("title").isNotNull() & (F.length("title") > 0))
        .filter(F.col("external_id").isNotNull())
    )
    jobs = deduplicate(jobs)

    # Skills: join every job with every skill and keep those found in the posting text
    skills = spark.createDataFrame(SKILLS, ["skill", "pattern"])
    job_skills = (
        jobs.select("job_key", F.lower(F.concat_ws(" ", F.col("title"), F.col("description_clean"))).alias("search_text"))
        .crossJoin(F.broadcast(skills))
        .where(F.expr("search_text RLIKE pattern"))
        .groupBy("job_key")
        .agg(F.array_sort(F.collect_set("skill")).alias("skills"))
    )

    jobs_with_skills = jobs.join(job_skills, on="job_key", how="left")

    jobs_path = config.PROCESSED_DIR / "jobs"
    skills_path = config.PROCESSED_DIR / "job_skills"
    jobs_with_skills.write.mode("overwrite").parquet(str(jobs_path))
    job_skills.select("job_key", F.explode("skills").alias("skill")).write.mode("overwrite").parquet(str(skills_path))

    jobs_count = jobs_with_skills.count()
    skill_rows = job_skills.select(F.size("skills").alias("n")).agg(F.sum("n")).collect()[0][0] or 0
    log.info("Parquet saved to %s and %s", jobs_path.relative_to(config.ROOT_DIR), skills_path.relative_to(config.ROOT_DIR))
    log.info("Jobs after cleaning: %s | skill rows: %s", jobs_count, skill_rows)

    spark.stop()


if __name__ == "__main__":
    sys.exit(main())
