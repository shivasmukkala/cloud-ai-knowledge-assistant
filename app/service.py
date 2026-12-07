"""Ties retrieval and generation together. The API layer only talks to this class."""

from __future__ import annotations

import time
from dataclasses import dataclass

from app.config import Settings
from app.llm import AnswerGenerator, get_generator
from app.retrieval.bm25 import BM25Index, ScoredChunk, query_coverage
from app.retrieval.chunking import chunk_document, load_directory

NO_ANSWER = "The knowledge base does not cover this question. Please raise a support ticket."


@dataclass
class Answer:
    answer: str
    grounded: bool
    sources: list[ScoredChunk]
    provider: str
    latency_ms: int


class KnowledgeService:
    def __init__(self, settings: Settings, generator: AnswerGenerator | None = None) -> None:
        self.settings = settings
        self.generator = generator or get_generator(settings)
        self.index = BM25Index()
        if settings.knowledge_base_dir.exists():
            self.index.add(
                load_directory(
                    settings.knowledge_base_dir,
                    settings.chunk_size_words,
                    settings.chunk_overlap_words,
                )
            )

    def add_document(self, source: str, markdown: str) -> int:
        chunks = chunk_document(
            source, markdown, self.settings.chunk_size_words, self.settings.chunk_overlap_words
        )
        self.index.add(chunks)
        return len(chunks)

    def search(self, query: str, top_k: int | None = None) -> list[ScoredChunk]:
        return self.index.search(query, top_k or self.settings.top_k)

    def _is_relevant(self, question: str, passages: list[ScoredChunk]) -> bool:
        if not passages or passages[0].score < self.settings.min_score:
            return False
        best = max(query_coverage(question, f"{p.chunk.title} {p.chunk.text}") for p in passages)
        return best >= self.settings.min_query_coverage

    def ask(self, question: str, top_k: int | None = None) -> Answer:
        start = time.perf_counter()
        passages = self.search(question, top_k)
        # Guardrail: do not call the model when nothing relevant was found.
        if not self._is_relevant(question, passages):
            text, grounded = NO_ANSWER, False
        else:
            text, grounded = self.generator.generate(question, passages), True
        return Answer(
            answer=text,
            grounded=grounded,
            sources=passages if grounded else [],
            provider=self.generator.name,
            latency_ms=int((time.perf_counter() - start) * 1000),
        )
