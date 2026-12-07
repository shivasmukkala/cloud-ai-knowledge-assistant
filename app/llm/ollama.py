"""Local LLM through Ollama (https://ollama.com). No data leaves the machine."""

from __future__ import annotations

import httpx

from app.llm import SYSTEM_PROMPT, build_context
from app.retrieval.bm25 import ScoredChunk


class OllamaGenerator:
    name = "ollama"

    def __init__(self, base_url: str, model: str, timeout: float = 120.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def generate(self, question: str, passages: list[ScoredChunk]) -> str:
        payload = {
            "model": self.model,
            "stream": False,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"Passages:\n{build_context(passages)}\n\nQuestion: {question}",
                },
            ],
        }
        resp = httpx.post(f"{self.base_url}/api/chat", json=payload, timeout=self.timeout)
        resp.raise_for_status()
        return resp.json()["message"]["content"].strip()
