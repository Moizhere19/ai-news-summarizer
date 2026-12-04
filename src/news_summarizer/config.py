from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    model: str = "qwen2.5:7b"
    database_path: Path = Path("data/news.sqlite3")
    max_content_chars: int = 12000

    @classmethod
    def from_environment(cls) -> "Settings":
        return cls(
            model=os.getenv("OLLAMA_MODEL", cls.model),
            database_path=Path(os.getenv("NEWS_DATABASE", str(cls.database_path))),
            max_content_chars=int(os.getenv("NEWS_MAX_CONTENT_CHARS", str(cls.max_content_chars))),
        )
