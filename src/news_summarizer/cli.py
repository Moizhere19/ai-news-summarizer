from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from .config import Settings
from .digest import DigestItem, render_json_text, render_markdown
from .feeds import fetch_feed
from .sources import DEFAULT_FEEDS
from .storage import NewsStore
from .summarizer import OllamaSummarizer


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Local Ollama-powered news summarizer")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("sources", help="List configured feed sources")
    fetch_parser = subparsers.add_parser("fetch", help="Fetch and store RSS articles")
    fetch_parser.add_argument("--source", choices=DEFAULT_FEEDS, action="append")
    subparsers.add_parser("summarize", help="Summarize stored articles with Ollama")
    digest_parser = subparsers.add_parser("digest", help="Render stored summaries")
    digest_parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    digest_parser.add_argument("--output", type=Path)
    demo_parser = subparsers.add_parser("demo", help="Render a synthetic digest without RSS or Ollama")
    demo_parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    demo_parser.add_argument("--output", type=Path)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "sources":
        print(json.dumps(DEFAULT_FEEDS, indent=2))
        return 0
    if args.command == "fetch":
        settings = Settings.from_environment()
        store = NewsStore(settings.database_path)
        source_names = args.source or list(DEFAULT_FEEDS)
        stored = 0
        for source_name in source_names:
            for article in fetch_feed(DEFAULT_FEEDS[source_name]):
                stored += int(store.save_article(article))
        print(json.dumps({"sources": source_names, "new_articles": stored}, indent=2))
        return 0
    if args.command == "summarize":
        from .ollama_client import OllamaClient

        settings = Settings.from_environment()
        store = NewsStore(settings.database_path)
        summarizer = OllamaSummarizer(
            OllamaClient(), model=settings.model, max_content_chars=settings.max_content_chars
        )
        summarized = 0
        for article in store.list_articles(summarized=False):
            summary = summarizer.summarize(article)
            store.save_summary(summary)
            summarized += 1
        print(json.dumps({"summarized": summarized}, indent=2))
        return 0
    if args.command == "demo":
        from .demo import demo_items

        _write_digest(demo_items(), args.format, args.output)
        return 0
    if args.command == "digest":
        settings = Settings.from_environment()
        store = NewsStore(settings.database_path)
        items = [
            (article, summary)
            for article in store.list_articles(summarized=True)
            if (summary := store.get_summary(article.url)) is not None
        ]
        _write_digest(items, args.format, args.output)
        return 0
    return 1


def _write_digest(items: list[DigestItem], format: str, output: Path | None) -> None:
    rendered = render_markdown(items) if format == "markdown" else render_json_text(items) + "\n"
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")


if __name__ == "__main__":
    raise SystemExit(main())
