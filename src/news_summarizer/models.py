from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class Article:
    title: str
    url: str
    source: str
    content: str
    published_at: datetime | None = None


@dataclass(frozen=True)
class Summary:
    headline: str
    summary: str
    key_points: list[str] = field(default_factory=list)
    source_url: str = ""
