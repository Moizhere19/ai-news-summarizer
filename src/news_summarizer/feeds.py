from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import Any

from .models import Article


def parse_feed_entries(payload: Mapping[str, Any]) -> list[Article]:
    feed = payload.get("feed", {})
    source = str(feed.get("title", "Unknown source")) if isinstance(feed, Mapping) else "Unknown source"
    entries = payload.get("entries", [])
    if not isinstance(entries, list):
        return []

    articles: list[Article] = []
    for entry in entries:
        if not isinstance(entry, Mapping):
            continue
        title = str(entry.get("title", "")).strip()
        url = str(entry.get("link", "")).strip()
        if not title or not url:
            continue
        published_at = _parse_date(entry.get("published"))
        content = str(entry.get("summary") or entry.get("description") or "").strip()
        articles.append(
            Article(
                title=title,
                url=url,
                source=source,
                content=content,
                published_at=published_at,
            )
        )
    return articles


def fetch_feed(url: str, timeout: float = 20.0) -> list[Article]:
    import feedparser
    import httpx

    response = httpx.get(url, timeout=timeout, follow_redirects=True)
    response.raise_for_status()
    parsed = feedparser.parse(response.content)
    if getattr(parsed, "bozo", False) and not parsed.entries:
        raise ValueError(f"could not parse feed: {url}")
    return parse_feed_entries(parsed)


def _parse_date(value: object) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        return parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None
