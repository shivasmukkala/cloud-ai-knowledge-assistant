"""A small, dependency-free BM25 index.

BM25 is the ranking function behind most search engines. It needs no model
download or GPU, so the assistant runs anywhere, and its scores are easy to
explain. The Retriever interface lets a vector store (for example pgvector)
replace it later without touching the API.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

from app.retrieval.chunking import Chunk

_TOKEN = re.compile(r"[a-z0-9]+")
_STOPWORDS = frozenset(
    "a an and are as at be by can do does for from how i in is it my of on or the this to "
    "what when where which why with you your".split()
)


def _stem(token: str) -> str:
    """Very light suffix stripping so "deployments", "deploying" and "deploy" match."""
    for suffix in ("ments", "ment", "ings", "ing", "ed", "es", "s"):
        if token.endswith(suffix) and len(token) - len(suffix) >= 4:
            return token[: -len(suffix)]
    return token


def tokenize(text: str) -> list[str]:
    return [_stem(t) for t in _TOKEN.findall(text.lower()) if t not in _STOPWORDS]


def query_coverage(query: str, text: str) -> float:
    """Share of the query's terms that appear in the text (0 to 1)."""
    terms = set(tokenize(query))
    return len(terms & set(tokenize(text))) / len(terms) if terms else 0.0


@dataclass
class ScoredChunk:
    chunk: Chunk
    score: float


class BM25Index:
    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1, self.b = k1, b
        self.chunks: list[Chunk] = []
        self._tfs: list[Counter] = []
        self._df: Counter = Counter()
        self._avgdl = 0.0

    def __len__(self) -> int:
        return len(self.chunks)

    def add(self, chunks: list[Chunk]) -> None:
        for chunk in chunks:
            tokens = tokenize(f"{chunk.title} {chunk.text}")
            tf = Counter(tokens)
            self.chunks.append(chunk)
            self._tfs.append(tf)
            self._df.update(tf.keys())
        total = sum(sum(tf.values()) for tf in self._tfs)
        self._avgdl = total / len(self._tfs) if self._tfs else 0.0

    def _idf(self, term: str) -> float:
        n, df = len(self.chunks), self._df.get(term, 0)
        return math.log(1 + (n - df + 0.5) / (df + 0.5))

    def search(self, query: str, top_k: int = 4) -> list[ScoredChunk]:
        terms = tokenize(query)
        if not terms or not self.chunks:
            return []
        results: list[ScoredChunk] = []
        for chunk, tf in zip(self.chunks, self._tfs, strict=True):
            dl = sum(tf.values())
            score = 0.0
            for term in terms:
                f = tf.get(term, 0)
                if f:
                    denom = f + self.k1 * (1 - self.b + self.b * dl / (self._avgdl or 1))
                    score += self._idf(term) * f * (self.k1 + 1) / denom
            if score > 0:
                results.append(ScoredChunk(chunk, round(score, 4)))
        results.sort(key=lambda r: r.score, reverse=True)
        return results[:top_k]
