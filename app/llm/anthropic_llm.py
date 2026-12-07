"""Claude through the official Anthropic Python SDK.

Credentials: set ANTHROPIC_API_KEY, or sign in once with `ant auth login`.
"""

from __future__ import annotations

import anthropic

from app.llm import SYSTEM_PROMPT, build_context
from app.retrieval.bm25 import ScoredChunk


class AnthropicGenerator:
    name = "anthropic"

    def __init__(self, model: str, effort: str = "low") -> None:
        self.model = model
        self.effort = effort
        self.client = anthropic.Anthropic()

    def generate(self, question: str, passages: list[ScoredChunk]) -> str:
        response = self.client.beta.messages.create(
            model=self.model,
            max_tokens=16000,
            system=SYSTEM_PROMPT,
            output_config={"effort": self.effort},
            # If a safety classifier declines, let the API retry on a suitable model.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            messages=[
                {
                    "role": "user",
                    "content": f"Passages:\n{build_context(passages)}\n\nQuestion: {question}",
                }
            ],
        )
        if response.stop_reason == "refusal":
            return "The assistant could not answer this question. Please raise a support ticket."
        return "".join(b.text for b in response.content if b.type == "text").strip()
