"""Data sources.

Each source has its own file and all return the same shape, so you can switch
sources without touching the rest of the pipeline.
"""
from __future__ import annotations

from .base import BaseSource, Page
from .jobicy import JobicySource
from .remoteok import RemoteOkSource

SOURCES: dict[str, type[BaseSource]] = {
    "jobicy": JobicySource,
    "remoteok": RemoteOkSource,
}


def get_source(name: str) -> BaseSource:
    try:
        return SOURCES[name]()
    except KeyError:
        available = ", ".join(sorted(SOURCES))
        raise SystemExit(f"Unknown source: {name}. Available: {available}") from None
