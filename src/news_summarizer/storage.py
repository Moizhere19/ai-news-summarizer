from __future__ import annotations

import sqlite3
import json
from pathlib import Path
from datetime import datetime

from .models import Article, Summary


class NewsStore:
    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)
        self._initialize()

    def _initialize(self) -> None:
        Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.database_path) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS articles (
                    url TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    source TEXT NOT NULL,
                    content TEXT NOT NULL,
                    published_at TEXT,
                    headline TEXT,
                    summary TEXT,
                    key_points TEXT
                )
                """
            )

    def save_article(self, article: Article) -> bool:
        with sqlite3.connect(self.database_path) as connection:
            cursor = connection.execute(
                """
                INSERT OR IGNORE INTO articles
                (url, title, source, content, published_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    article.url,
                    article.title,
                    article.source,
                    article.content,
                    article.published_at.isoformat() if article.published_at else None,
                ),
            )
        return cursor.rowcount == 1

    def save_summary(self, summary: Summary) -> None:
        with sqlite3.connect(self.database_path) as connection:
            connection.execute(
                """
                UPDATE articles
                SET headline = ?, summary = ?, key_points = ?
                WHERE url = ?
                """,
                (summary.headline, summary.summary, json.dumps(summary.key_points), summary.source_url),
            )

    def list_articles(self, summarized: bool | None = None) -> list[Article]:
        query = "SELECT title, url, source, content, published_at FROM articles"
        parameters: tuple[object, ...] = ()
        if summarized is True:
            query += " WHERE headline IS NOT NULL"
        elif summarized is False:
            query += " WHERE headline IS NULL"
        query += " ORDER BY COALESCE(published_at, '') DESC"

        with sqlite3.connect(self.database_path) as connection:
            rows = connection.execute(query, parameters).fetchall()
        return [
            Article(
                title=row[0],
                url=row[1],
                source=row[2],
                content=row[3],
                published_at=datetime.fromisoformat(row[4]) if row[4] else None,
            )
            for row in rows
        ]

    def get_summary(self, url: str) -> Summary | None:
        with sqlite3.connect(self.database_path) as connection:
            row = connection.execute(
                "SELECT headline, summary, key_points, url FROM articles WHERE url = ? AND headline IS NOT NULL",
                (url,),
            ).fetchone()
        if row is None:
            return None
        return Summary(
            headline=row[0],
            summary=row[1],
            key_points=json.loads(row[2] or "[]"),
            source_url=row[3],
        )
