from __future__ import annotations

import json
from collections.abc import Iterable
from typing import Any

from .models import Article, Summary

DigestItem = tuple[Article, Summary]


def render_markdown(items: Iterable[DigestItem]) -> str:
    lines = ["# News Digest", ""]
    for article, summary in items:
        lines.extend(
            [
                f"## [{summary.headline}]({summary.source_url})",
                f"**Source:** {article.source}",
                "",
                summary.summary,
                "",
                "**Key points**",
            ]
        )
        lines.extend(f"- {point}" for point in summary.key_points)
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_json(items: Iterable[DigestItem]) -> list[dict[str, Any]]:
    return [
        {
            "headline": summary.headline,
            "summary": summary.summary,
            "key_points": summary.key_points,
            "source": article.source,
            "source_url": summary.source_url,
        }
        for article, summary in items
    ]


def render_json_text(items: Iterable[DigestItem]) -> str:
    return json.dumps(render_json(items), indent=2)
