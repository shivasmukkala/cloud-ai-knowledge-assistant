"""Answer generators. Each one turns a question plus retrieved passages into an answer."""

from __future__ import annotations

from typing import Protocol

from app.config import Settings
from app.retrieval.bm25 import ScoredChunk


class AnswerGenerator(Protocol):
    name: str

    def generate(self, question: str, passages: list[ScoredChunk]) -> str: ...


SYSTEM_PROMPT = (
    "You are a support knowledge assistant for a cloud platform team. Answer the user's "
    "question using only the numbered passages provided. Cite the passages you used as [1], "
    "[2] and so on. If the passages do not contain the answer, say that the knowledge base "
    "does not cover it and suggest raising a support ticket. Keep answers short and practical."
)


def build_context(passages: list[ScoredChunk]) -> str:
    return "\n\n".join(
        f"[{i}] ({p.chunk.title})\n{p.chunk.text}" for i, p in enumerate(passages, start=1)
    )


def get_generator(settings: Settings) -> AnswerGenerator:
    provider = settings.llm_provider.lower()
    if provider == "extractive":
        from app.llm.extractive import ExtractiveGenerator

        return ExtractiveGenerator()
    if provider == "ollama":
        from app.llm.ollama import OllamaGenerator

        return OllamaGenerator(settings.ollama_url, settings.ollama_model)
    if provider == "anthropic":
        from app.llm.anthropic_llm import AnthropicGenerator

        return AnthropicGenerator(settings.anthropic_model, settings.anthropic_effort)
    raise ValueError(f"Unknown llm_provider: {settings.llm_provider!r}")
