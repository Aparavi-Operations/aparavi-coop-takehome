"""Baseline regex-based PII detection and redaction."""

from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class PiiMatch:
    """A single detected PII span inside a text string."""

    label: str
    start: int
    end: int
    text: str


# Baseline regex rules. Intentionally simple; your eval harness will help
# expose where these rules over-match (false positives) or under-match (false negatives).
PII_PATTERNS: dict[str, re.Pattern[str]] = {
    "EMAIL": re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),
    "PHONE": re.compile(
        r"(?<!\d)(?:\+?1[-.\s]?)?(?:\(\d{3}\)|\d{3})[-.\s]\d{3}[-.\s]\d{4}(?!\d)"
    ),
    "SIN_SSN": re.compile(
        r"\b\d{3}[-\s]\d{3}[-\s]\d{3}\b|\b\d{3}-\d{2}-\d{4}\b"
    ),
}


def detect(text: str) -> list[PiiMatch]:
    """Return all baseline PII matches in text, sorted by start offset."""
    if not text:
        return []

    matches: list[PiiMatch] = []
    for label, pattern in PII_PATTERNS.items():
        for m in pattern.finditer(text):
            matches.append(
                PiiMatch(
                    label=label,
                    start=m.start(),
                    end=m.end(),
                    text=m.group(0),
                )
            )

    matches.sort(key=lambda item: (item.start, item.end))
    return matches


def redact(text: str) -> tuple[str, list[PiiMatch]]:
    """Replace detected PII spans with [REDACTED_<LABEL>] placeholders.

    Returns the redacted string and the list of matches found.
    """
    matches = detect(text)
    if not matches:
        return text, []

    redacted = text
    for match in sorted(matches, key=lambda item: item.start, reverse=True):
        placeholder = f"[REDACTED_{match.label}]"
        redacted = redacted[: match.start] + placeholder + redacted[match.end :]

    return redacted, matches
