"""Fictional input for a deterministic CLI demonstration."""

from .digest import DigestItem
from .models import Article
from .summarizer import parse_summary_response

import json


def demo_items() -> list[DigestItem]:
    article = Article(
        title="Library pilots a weekend repair workshop",
        url="https://example.invalid/news-demo/repair-workshop",
        source="Fictional Portfolio Demo",
        content=(
            "A library plans two Saturday repair sessions. "
            "The sessions are free, and visitors are asked to reserve a spot."
        ),
    )
    example_response = {
        "headline": "Library plans two free repair workshops",
        "summary": "A fictional library is testing a weekend workshop for basic repairs.",
        "key_points": ["Two Saturday sessions are planned.", "Participants reserve a spot at no charge."],
        "source_url": article.url,
    }
    return [(article, parse_summary_response(json.dumps(example_response), article))]
