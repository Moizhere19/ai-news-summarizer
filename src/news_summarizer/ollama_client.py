from __future__ import annotations

from typing import Any

import ollama


class OllamaClient:
    def chat(self, *, model: str, messages: list[dict[str, str]]) -> Any:
        return ollama.chat(model=model, messages=messages, format="json")
