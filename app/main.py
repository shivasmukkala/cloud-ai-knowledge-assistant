"""FastAPI application. Interactive API docs are served at /docs."""

from __future__ import annotations

from functools import lru_cache
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from app import __version__
from app.config import get_settings
from app.service import KnowledgeService

app = FastAPI(
    title="Cloud AI Knowledge Assistant",
    version=__version__,
    description="Ask questions about cloud operations runbooks and get answers with cited sources.",
)


@lru_cache
def get_service() -> KnowledgeService:
    return KnowledgeService(get_settings())


class AskRequest(BaseModel):
    question: str = Field(
        min_length=3, max_length=1000, examples=["How do I roll back a failed deployment?"]
    )
    top_k: int | None = Field(default=None, ge=1, le=10)


class Source(BaseModel):
    id: str
    title: str
    source: str
    score: float
    excerpt: str


class AskResponse(BaseModel):
    answer: str
    grounded: bool
    sources: list[Source]
    provider: str
    latency_ms: int


class DocumentIn(BaseModel):
    source: str = Field(min_length=1, max_length=200, examples=["runbooks/new-runbook.md"])
    content: str = Field(min_length=1, max_length=200_000)


def _source(s) -> Source:
    text = s.chunk.text
    return Source(
        id=s.chunk.id,
        title=s.chunk.title,
        source=s.chunk.source,
        score=s.score,
        excerpt=text[:300] + ("…" if len(text) > 300 else ""),
    )


ServiceDep = Annotated[KnowledgeService, Depends(get_service)]


@app.get("/health")
def health(service: ServiceDep) -> dict:
    return {
        "status": "ok",
        "version": __version__,
        "chunks": len(service.index),
        "provider": service.generator.name,
    }


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest, service: ServiceDep) -> AskResponse:
    try:
        result = service.ask(req.question, req.top_k)
    except Exception as exc:  # LLM provider unavailable, timeouts, etc.
        raise HTTPException(
            status_code=502, detail=f"Answer generation failed: {type(exc).__name__}"
        ) from exc
    return AskResponse(
        answer=result.answer,
        grounded=result.grounded,
        sources=[_source(s) for s in result.sources],
        provider=result.provider,
        latency_ms=result.latency_ms,
    )


@app.get("/search", response_model=list[Source])
def search(service: ServiceDep, q: str, top_k: int = 4) -> list[Source]:
    return [_source(s) for s in service.search(q, top_k)]


@app.post("/documents", status_code=201)
def add_document(doc: DocumentIn, service: ServiceDep) -> dict:
    added = service.add_document(doc.source, doc.content)
    return {"source": doc.source, "chunks_added": added, "total_chunks": len(service.index)}
