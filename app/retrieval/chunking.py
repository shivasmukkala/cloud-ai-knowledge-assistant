"""Split markdown documents into overlapping, section-aware chunks."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Chunk:
    id: str
    source: str
    title: str
    text: str
    metadata: dict = field(default_factory=dict)


_HEADING = re.compile(r"^(#{1,6})\s+(.*)$")


def _sections(markdown: str) -> list[tuple[str, str]]:
    """Return (heading, body) pairs so a chunk never mixes two sections."""
    sections: list[tuple[str, list[str]]] = [("", [])]
    for line in markdown.splitlines():
        m = _HEADING.match(line)
        if m:
            sections.append((m.group(2).strip(), []))
        else:
            sections[-1][1].append(line)
    return [(h, "\n".join(body).strip()) for h, body in sections if "\n".join(body).strip()]


def chunk_document(source: str, markdown: str, size: int = 120, overlap: int = 30) -> list[Chunk]:
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")
    title_match = re.search(r"^#\s+(.*)$", markdown, re.MULTILINE)
    doc_title = title_match.group(1).strip() if title_match else Path(source).stem
    chunks: list[Chunk] = []
    for heading, body in _sections(markdown):
        words = body.split()
        start = 0
        while start < len(words):
            piece = " ".join(words[start : start + size])
            section = heading if heading and heading != doc_title else ""
            chunks.append(
                Chunk(
                    id=f"{source}#{len(chunks)}",
                    source=source,
                    title=f"{doc_title} > {section}" if section else doc_title,
                    text=piece,
                )
            )
            if start + size >= len(words):
                break
            start += size - overlap
    return chunks


def load_directory(directory: Path, size: int = 120, overlap: int = 30) -> list[Chunk]:
    chunks: list[Chunk] = []
    for path in sorted(directory.glob("**/*.md")):
        rel = path.relative_to(directory).as_posix()
        chunks.extend(chunk_document(rel, path.read_text(encoding="utf-8"), size, overlap))
    return chunks
