"""Unit tests for the mini sanitization pipeline."""

from src.pipeline import Document, build_vector_payloads, process_document


def test_empty_document_returns_no_chunks() -> None:
    doc = Document(doc_id="empty-1", text="", metadata={"department": "ops"})
    assert process_document(doc) == []


def test_basic_pii_redaction_in_single_chunk() -> None:
    doc = Document(
        doc_id="single-1",
        text="Email alice@example.com or call 604-555-0123 regarding SIN 123-456-789.",
        metadata={"department": "hr"},
    )
    chunks = process_document(doc, chunk_size=200)
    assert len(chunks) == 1
    assert "alice@example.com" not in chunks[0].text
    assert "604-555-0123" not in chunks[0].text
    assert "123-456-789" not in chunks[0].text
    assert "[REDACTED_EMAIL]" in chunks[0].text
    assert "[REDACTED_PHONE]" in chunks[0].text
    assert "[REDACTED_SIN_SSN]" in chunks[0].text
    assert chunks[0].pii_redacted_count == 3


def test_adjacent_pii_on_same_line_redacted_cleanly() -> None:
    doc = Document(
        doc_id="adj-1",
        text="Contact: priya@northstar.io / 604-555-0148 (backup: 778-555-0193)",
        metadata={"department": "support"},
    )
    chunks = process_document(doc, chunk_size=200)
    assert len(chunks) == 1
    assert chunks[0].text == (
        "Contact: [REDACTED_EMAIL] / [REDACTED_PHONE] (backup: [REDACTED_PHONE])"
    )


def test_build_vector_payloads_preserves_ids_and_indices() -> None:
    doc = Document(
        doc_id="multi-1",
        text="A" * 250,
        metadata={"department": "engineering"},
    )
    payloads = build_vector_payloads([doc], chunk_size=200)
    assert len(payloads) == 2
    assert payloads[0]["id"] == "multi-1::chunk-0"
    assert payloads[1]["id"] == "multi-1::chunk-1"
    assert payloads[0]["chunk_index"] == 0
    assert payloads[1]["chunk_index"] == 1


def test_pii_spanning_chunk_boundary_is_redacted() -> None:
    """Regression test: PII crossing the 200-char chunk boundary must not leak."""
    prefix = "A" * 196
    sin_value = "731-204-889"
    doc = Document(
        doc_id="boundary-1",
        text=f"{prefix}{sin_value} confidential note",
        metadata={"department": "compliance"},
    )
    chunks = process_document(doc, chunk_size=200)
    combined = " ".join(c.text for c in chunks)
    assert "731-204-889" not in combined
    assert "731-" not in combined
    assert "-889" not in combined
    assert "[REDACTED_SIN_SSN]" in combined
