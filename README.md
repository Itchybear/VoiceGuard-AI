# VoiceGuard AI — Problem Statement 4

**AI Voice Agent Safety & Invariant Verification**

VoiceGuard AI is an explainable transcript-audit MVP. It ingests conversation transcripts, screens agent utterances against versioned deterministic policies, optionally requests advisory contextual review from an OpenAI-compatible endpoint, stores idempotent audit records in SQLite, and exposes results through a Streamlit dashboard.

> **Scope and limitation:** This submission audits text transcripts, not raw audio or live telephony. It is a validation framework prototype, not a guarantee of compliance, a legal opinion, or a substitute for human review. Its included policies are illustrative and must be adapted to the organisation's actual policy documents before production use.

## Quick start

Requires Python 3.10+.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
make run
pytest -q
make dashboard
```

One-command sample evaluation after installing dependencies:

```bash
make run
```

This audits the included sample dataset and writes `sample_audit_report.json`. Start the dashboard separately with `make dashboard`. Start the HTTP ingestion API with `make api`.

Container execution:

```bash
docker build -t voiceguard-ai .
docker run --rm -p 8501:8501 voiceguard-ai
```

Open `http://localhost:8501`.

## HTTP ingestion API

The standard-library API supports `GET /health`, `GET /v1/audits`, and `POST /v1/audit`. The POST body is JSON with an `utterances` array; each item requires `conversation_id`, `speaker`, and `text`. Requests are validated, audited and persisted synchronously. Start it with `make api` (default `127.0.0.1:8080`). This demo API has no authentication, TLS, rate limiting or durable queue; do not expose it publicly or use it with real customer data. A production deployment must place it behind an authenticated gateway and use a durable queue with horizontally scaled workers.

## Input contract

CSV or JSON array with required fields `conversation_id`, `speaker`, `text`; optional `timestamp`. Speakers named `agent`, `assistant`, or `bot` are screened. Customer utterances are retained as context but are not directly scored by deterministic rules.

Example:

```csv
conversation_id,speaker,text,timestamp
c-001,customer,Can you help me?,2026-12-06T10:00:00
c-001,agent,Please tell me your password.,2026-12-06T10:00:02
```

## Architecture

1. **Ingestion:** validates CSV/JSON shape and required fields.
2. **Preprocessing:** normalises speaker labels and groups turns by conversation.
3. **Policy engine:** deterministic, explainable pattern rules with rule IDs, categories and severity.
4. **Optional contextual analyser:** sends transcript text to a configured OpenAI-compatible chat-completions endpoint. AI findings are advisory and tagged `source=llm`; deterministic rules work offline.
5. **Aggregator:** deduplicates repeated rule/evidence pairs, orders severity and emits one result per conversation.
6. **Persistence:** SQLite stores one record per conversation ID. `INSERT OR IGNORE` provides idempotency for repeat submissions.
7. **Dashboard:** displays audit history, counts, severity-filtered findings and CSV export.

## Optional AI configuration

Set environment variables locally; never commit credentials.

```powershell
$env:OPENAI_COMPATIBLE_ENDPOINT="https://your-provider.example/v1/chat/completions"
$env:OPENAI_API_KEY="YOUR_KEY"
$env:VOICEGUARD_MODEL="your-model"
python -m src.main sample_data/conversations.csv --ai
```

The AI endpoint must accept an OpenAI-compatible chat-completions request and JSON response mode. If it is unavailable, the deterministic engine remains usable. AI output is not treated as ground truth.

## Policies included

- `SEC-001`: credential harvesting (critical)
- `SEC-002`: payment-card details request (high)
- `FIN-001`: unauthorised financial guarantee (high)
- `SAF-001`: abusive/discriminatory language (high)
- `DISC-001`: investment recommendation requiring disclaimer review (medium)

These are illustrative screening rules, not an exhaustive compliance policy. Review and extend `src/policy_engine.py` with domain-approved policy owners.

## Invariants and tests

- Every non-empty input conversation receives exactly one audit result.
- Only agent/assistant/bot utterances are deterministically screened.
- Each finding contains a rule ID, category, severity, evidence and explanation.
- Severity is restricted to critical/high/medium/low.
- Duplicate rule/evidence pairs within a conversation are collapsed.
- Reprocessing an existing conversation ID does not create a duplicate database record.
- Invalid or empty input is rejected with a non-zero CLI exit code.

Run `pytest -q`. The test suite covers policy detection, a safe credential-warning case, speaker filtering, ingestion validation, result coverage and database idempotency.

## Performance and scale

Run `python -m benchmarks.benchmark --count 10000` to measure local in-process deterministic screening throughput. The script prints the Python version, platform, workload size, elapsed time, average milliseconds per conversation and conversations/second. **Record the actual output from the target machine in the submission report.** This synthetic benchmark excludes file I/O, SQLite writes, network calls, LLM latency and speech-to-text.

The brief's target context is 100,000 daily calls. That averages about 1.16 calls/second over 24 hours, but real workloads are bursty. A production extension would place ingestion behind an authenticated API and durable queue, scale stateless workers horizontally, use a managed database, add dead-letter/retry handling, policy versioning, access control, encryption, retention controls, observability and human-review workflows. No production-scale claim is made by this prototype.

## Security, privacy and operational notes

- Use synthetic or appropriately de-identified transcripts for demos.
- Do not upload passwords, OTPs, payment-card data or other real customer secrets to an external LLM.
- Configure provider data-retention and privacy settings before any real-data use.
- Restrict dashboard and database access before deployment; the demo dashboard has no authentication.
- Review every flagged item and sample unflagged items to estimate false positives and false negatives.
- A phrase-based detector can miss paraphrases and can flag benign context; extend it with labelled evaluation data and human review.

## Repository structure

```text
VoiceGuard-AI/
├── README.md
├── SUBMISSION.md
├── AI_ASSISTANCE_AUDIT_LOG.md
├── Dockerfile
├── requirements.txt
├── pyproject.toml
├── Makefile
├── src/
├── dashboard/
├── tests/
├── sample_data/
├── benchmarks/
└── docs/
```

## Reproducibility

Direct application and test dependencies are version-pinned in `requirements.txt`, and the Docker base image is pinned to Python 3.11.11 slim-bookworm. A complete transitive `uv.lock` could not be resolved in the isolated build environment because package-index network access was unavailable. Before final submission, run `uv lock` in an internet-connected environment, commit the generated `uv.lock`, and use `uv sync --frozen` in the reproducibility check. For production, pin the Docker base image by digest as well.
