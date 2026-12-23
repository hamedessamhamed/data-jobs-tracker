"""The contract every source must follow.

To add a new site:
1. Create a new file here, e.g. my_site.py
2. Create a class that inherits from BaseSource and implements fetch
3. Register it in SOURCES inside __init__.py
The rest of the pipeline works unchanged.
"""
from __future__ import annotations

from dataclasses import dataclass, field

USER_AGENT = "data-jobs-tracker/1.0 (portfolio project)"


@dataclass
class Page:
    """One page from the source: raw response plus normalized postings."""
    number: int
    payload_text: str
    records: list[dict] = field(default_factory=list)


class BaseSource:
    name = "base"

    def fetch(self, max_pages: int, page_size: int) -> list[Page]:
        raise NotImplementedError

    def _record(self, **kwargs) -> dict:
        """Unified shape for a posting. Every source returns exactly these keys."""
        return {
            "source": self.name,
            "external_id": str(kwargs.get("external_id") or ""),
            "title": (kwargs.get("title") or "").strip(),
            "company": (kwargs.get("company") or "").strip(),
            "category": (kwargs.get("category") or "").strip(),
            "job_type": (kwargs.get("job_type") or "").strip(),
            "location": (kwargs.get("location") or "").strip(),
            "salary": (kwargs.get("salary") or "").strip(),
            "publication_date": kwargs.get("publication_date") or "",
            "url": (kwargs.get("url") or "").strip(),
            "description": kwargs.get("description") or "",
            "raw": kwargs.get("raw") or {},
        }


def as_text(value) -> str:
    """Some sources return a field as a string or a list: unify it here."""
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        return ", ".join(str(v) for v in value if v)
    return str(value)
