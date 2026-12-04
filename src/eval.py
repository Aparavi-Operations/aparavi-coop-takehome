"""Evaluation harness for PII detection quality and latency.

Run with:
    uv run python -m src.eval --data data/labeled_docs.jsonl
or:
    python -m src.eval --data data/labeled_docs.jsonl
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from src import pii


def load_dataset(path: Path) -> list[dict[str, Any]]:
    """Load labeled documents from a JSONL fixture."""
    records: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def evaluate(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Run pii.detect over labeled records and compute metrics.

    TODO: Implement this function to compute:
      - Entity-level precision, recall, and F1 (overall and per label: EMAIL, PHONE, SIN_SSN)
      - Average processing latency per document (in milliseconds)
      - Top false positives and false negatives for debugging rule gaps
    """
    _ = pii.detect  # Available detector entrypoint
    raise NotImplementedError("Implement evaluate() in src/eval.py")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Evaluate PII detector precision, recall, F1, and latency."
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=Path("data/labeled_docs.jsonl"),
        help="Path to labeled JSONL dataset.",
    )
    args = parser.parse_args()

    records = load_dataset(args.data)
    print(f"Loaded {len(records)} labeled documents from {args.data}")
    report = evaluate(records)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
