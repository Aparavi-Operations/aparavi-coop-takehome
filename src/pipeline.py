"""Mini document ingestion, chunking, and sanitization pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src import pii


@dataclass
class Document:
    """Raw enterprise document prior to chunking and vector publishing."""

    doc_id: str
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class VectorChunk:
    """Sanitized chunk ready for embedding and upsert to a vector store."""

    chunk_id: str
    doc_id: str
    chunk_index: int
    text: str
    metadata: dict[str, Any]
    pii_redacted_count: int


def chunk_text(text: str, chunk_size: int = 200, overlap: int = 0) -> list[str]:
    """Split text into fixed-size character chunks."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be >= 0 and < chunk_size")
    if not text or not text.strip():
        return []

    chunks: list[str] = []
    step = chunk_size - overlap
    start = 0
    while start < len(text):
        chunk = text[start : start + chunk_size]
        chunks.append(chunk)
        if start + chunk_size >= len(text):
            break
        start += step
    return chunks


def process_document(
    doc: Document,
    chunk_size: int = 200,
    overlap: int = 0,
) -> list[VectorChunk]:
    """Chunk a document and sanitize PII before building vector payloads."""
    raw_chunks = chunk_text(doc.text, chunk_size=chunk_size, overlap=overlap)
    results: list[VectorChunk] = []

    for idx, raw_chunk in enumerate(raw_chunks):
        sanitized_text, matches = pii.redact(raw_chunk)
        chunk_metadata = dict(doc.metadata)
        results.append(
            VectorChunk(
                chunk_id=f"{doc.doc_id}::chunk-{idx}",
                doc_id=doc.doc_id,
                chunk_index=idx,
                text=sanitized_text,
                metadata=chunk_metadata,
                pii_redacted_count=len(matches),
            )
        )

    return results


def build_vector_payloads(
    docs: list[Document],
    chunk_size: int = 200,
    overlap: int = 0,
) -> list[dict[str, Any]]:
    """Process a batch of documents into serializable vector database payloads."""
    payloads: list[dict[str, Any]] = []
    for doc in docs:
        for chunk in process_document(doc, chunk_size=chunk_size, overlap=overlap):
            payloads.append(
                {
                    "id": chunk.chunk_id,
                    "doc_id": chunk.doc_id,
                    "chunk_index": chunk.chunk_index,
                    "text": chunk.text,
                    "metadata": chunk.metadata,
                    "pii_redacted_count": chunk.pii_redacted_count,
                }
            )
    return payloads
