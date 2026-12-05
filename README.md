# Aparavi Co-op Take-Home: Mini Data Sanitization and Eval Pipeline

**Time budget:** 2 to 3 hours. Stop at 3 hours even if stretch ideas remain, and note what you would do next in `NOTES.md`.

**AI policy:** AI coding assistants (Copilot, Cursor, Claude, ChatGPT, etc.) are allowed and encouraged. You are responsible for every line you submit. In our follow-up call, we will walk through your code and ask you to make one small live change.

## Context

This mini-pipeline mimics a core piece of Aparavi's platform: taking raw enterprise documents, chunking them for a vector database, redacting personal information (PII), and measuring detection quality on labeled data.

## Getting the Code

Click **Use this template** → **Create a new repository** and set it to **Private**, or clone this repository and push it to a new private repository of your own.

Please do not fork this repository. Forks of a public repository are public, so your solution would be visible to other candidates.

## Quickstart

Requires Python 3.11+.

Using `uv`:
```bash
uv run pytest
uv run python -m src.eval --data data/labeled_docs.jsonl
```

Or using standard `venv`:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install "pytest>=8.0"
pytest
python -m src.eval --data data/labeled_docs.jsonl
```

Run all commands from the repository root. On a fresh checkout, one test fails and `src.eval` raises `NotImplementedError`. Both are expected: they are part of the tasks below.

## Repository Layout

```text
aparavi-coop-takehome/
├── README.md
├── NOTES.md                # Fill in your concise engineering notes (max 1 page)
├── pyproject.toml
├── src/
│   ├── pipeline.py         # Ingestion, fixed-size chunker, vector payload builder
│   ├── pii.py              # Regex-based PII detector and redactor
│   └── eval.py             # Stubbed evaluation entrypoint
├── data/
│   └── labeled_docs.jsonl  # 18 synthetic enterprise docs with ground-truth PII spans
└── tests/
    └── test_pipeline.py    # 4 passing tests + 1 failing test pointing to a subtle bug
```

## Tasks

### 1. Diagnose and fix two bugs in the existing pipeline (start in `src/pipeline.py`)
A QA check flagged that sensitive information is still reaching the final vector database payload on certain documents. Find both root causes, fix them, and add regression tests in `tests/`.

### 2. Build the evaluation harness (`src/eval.py`)
Run the detector against `data/labeled_docs.jsonl` and output a clean summary report containing:
* Entity-level **precision, recall, and F1** overall and broken down by PII type (`EMAIL`, `PHONE`, `SIN_SSN`).
* Average processing latency per document.
* A list of top false positives and false negatives so an engineer can see where rules fail.
* *Optional:* Improve the baseline detector rules in `src/pii.py` if your eval exposes obvious gaps, and report before/after metrics in `NOTES.md`.

### 3. Complete `NOTES.md` (maximum 1 page)
Cover:
* **Trade-offs:** For enterprise PII filtering, would you optimize for higher precision or higher recall, and why?
* **AI workflow:** Describe one specific place where an AI tool gave you a weak suggestion, missed an edge case, or needed steering during this task.
* **Scaling beyond rules:** Regex works for emails and SINs, but fails on context-dependent confidential data (like M&A codenames or compensation discussions). How would you layer NER or an LLM into this pipeline while controlling latency and token cost?

## Submission

Submit by the deadline in your interview invitation, in one of two ways:

- **Private GitHub repository (preferred):** add **brvi** as a collaborator.
- **Zip or git bundle:** reply to your interview invitation with it attached.

We care about clear code, reliable tests, and sharp reasoning, not extra features.
