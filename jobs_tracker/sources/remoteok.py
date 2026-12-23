"""Alternative source: RemoteOK, a public API with no key.

Shows that ingest is swappable: the same pipeline runs on it unchanged.
It fetches the latest postings and, having no industry filter like Jobicy,
keeps jobs whose title or tags contain a data keyword.
"""
from __future__ import annotations

import logging
import re

import requests

from .base import USER_AGENT, BaseSource, Page, as_text

log = logging.getLogger(__name__)

API_URL = "https://remoteok.com/api"

# Keywords that make a posting a "data job"
DATA_KEYWORDS = re.compile(
    r"(?i)\b(data|analytics|analyst|etl|elt|warehouse|bi|business\s+intelligence|"
    r"machine\s+learning|ml|ai|scientist|spark|sql|database)\b"
)


class RemoteOkSource(BaseSource):
    name = "remoteok"

    def fetch(self, max_pages: int, page_size: int) -> list[Page]:
        response = requests.get(
            API_URL,
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
            timeout=30,
        )
        response.raise_for_status()
        payload = response.json()

        # The first item in the response is legal info about the API, not a job
        jobs = [item for item in payload if item.get("id") and item.get("position")]

        records = []
        for job in jobs:
            if not self._is_data_job(job):
                continue
            records.append(self._normalize(job))

        log.info("RemoteOK: %s postings in response, %s are data jobs", len(jobs), len(records))
        return [Page(number=1, payload_text=response.text, records=records)]

    def _is_data_job(self, job: dict) -> bool:
        haystack = " ".join([job.get("position") or "", as_text(job.get("tags"))])
        return bool(DATA_KEYWORDS.search(haystack))

    def _normalize(self, job: dict) -> dict:
        salary = ""
        if job.get("salary_min") or job.get("salary_max"):
            salary = f"{job.get('salary_min') or '?'}-{job.get('salary_max') or '?'} USD"

        return self._record(
            external_id=job.get("id"),
            title=job.get("position"),
            company=job.get("company"),
            category=as_text(job.get("tags")),
            job_type="",
            location=job.get("location"),
            salary=salary,
            publication_date=job.get("date"),
            url=job.get("url") or job.get("apply_url"),
            description=job.get("description"),
            raw=job,
        )
