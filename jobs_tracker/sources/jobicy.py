"""Jobicy source: a remote jobs site with a public API, no key or signup.

Why it is the default:
- Returns clean JSON: title, company, location, type, publish date and full description.
- Has an industry filter, so only data jobs are fetched.
- No JavaScript or API key needed, plain requests is enough.

Attribution with a link is required: see the README and the report footer.
"""
from __future__ import annotations

import logging
import time

import requests

from .base import USER_AGENT, BaseSource, Page, as_text

log = logging.getLogger(__name__)

API_URL = "https://jobicy.com/api/v2/remote-jobs"
INDUSTRY = "data-science"  # the site's own filter: Data Science & Analytics


class JobicySource(BaseSource):
    name = "jobicy"

    def fetch(self, max_pages: int, page_size: int) -> list[Page]:
        pages: list[Page] = []
        cursor = None
        for page_number in range(1, max_pages + 1):
            params = {"count": min(page_size, 100), "industry": INDUSTRY}
            if cursor:
                params["cursor"] = cursor

            response = requests.get(
                API_URL,
                params=params,
                headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
                timeout=30,
            )
            response.raise_for_status()
            payload = response.json()

            jobs = payload.get("jobs") or []
            records = [self._normalize(job) for job in jobs]
            pages.append(Page(number=page_number, payload_text=response.text, records=records))
            log.info("Jobicy page %s: %s postings", page_number, len(records))

            cursor = payload.get("nextCursor")
            if not jobs or not payload.get("hasMore") or not cursor:
                break
            time.sleep(1)  # be polite to the source: no back-to-back requests

        return pages

    def _normalize(self, job: dict) -> dict:
        salary = ""
        minimum, maximum = job.get("salaryMin"), job.get("salaryMax")
        if minimum or maximum:
            details = f"{job.get('salaryCurrency') or ''} {job.get('salaryPeriod') or ''}"
            salary = f"{minimum or '?'}-{maximum or '?'} {details}".strip()

        return self._record(
            external_id=job.get("id"),
            title=job.get("jobTitle"),
            company=job.get("companyName"),
            category=as_text(job.get("jobIndustry")),
            job_type=as_text(job.get("jobType")),
            location=job.get("jobGeo"),
            salary=salary,
            publication_date=job.get("pubDate"),
            url=job.get("url"),
            description=job.get("jobDescription"),
            raw=job,
        )
