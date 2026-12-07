"""Offline fallback: answer with the most relevant sentences, no LLM needed.

Useful for demos without an API key, for CI, and as a baseline to compare LLM answers against.
"""

from __future__ import annotations

import re

from app.retrieval.bm25 import ScoredChunk, tokenize

_SENTENCE = re.compile(r"(?<=[.!?])\s+")


class ExtractiveGenerator:
    name = "extractive"

    def __init__(self, max_sentences: int = 3) -> None:
        self.max_sentences = max_sentences

    def generate(self, question: str, passages: list[ScoredChunk]) -> str:
        q_terms = set(tokenize(question))
        scored: list[tuple[int, int, int, str]] = []
        for p_idx, passage in enumerate(passages, start=1):
            for s_idx, sentence in enumerate(_SENTENCE.split(passage.chunk.text)):
                overlap = len(q_terms & set(tokenize(sentence)))
                if overlap:
                    scored.append((overlap, -p_idx, -s_idx, f"{sentence.strip()} [{p_idx}]"))
        if not scored:
            return "The knowledge base does not cover this question. Please raise a support ticket."
        best = sorted(scored, reverse=True)[: self.max_sentences]
        # Keep the original reading order of the chosen sentences.
        best.sort(key=lambda s: (-s[1], -s[2]))
        return " ".join(s[3] for s in best)
