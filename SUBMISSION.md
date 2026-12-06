# Problem 4 – AI Voice Agent Safety & Invariant Verification

**Candidate Name:** [Full Name]  
**Institution & Roll Identifier:** [College Name | Roll Number]  
**GitHub Repository Link:** [Repository URL]  
**Target Commit Hash:** [Frozen 7-to-40 character SHA]

## 1. Problem Definition

VoiceGuard AI is a transcript-audit framework prototype for screening autonomous voice-agent conversations for policy and safety risks. It processes conversation transcripts and produces explainable findings with evidence, severity and policy identifiers. The prototype audits text, not raw audio or live calls.

## 2. Solution Approach with use case

An operator uploads CSV/JSON transcripts. The ingestion layer validates required fields and groups utterances by conversation. A deterministic policy engine screens agent turns; an optional contextual AI analyser can identify nuanced risks. The aggregator deduplicates findings and produces one result per conversation. Results are persisted in SQLite and shown in a Streamlit dashboard.

The design favours deterministic, explainable rules for known high-risk patterns and treats AI findings as advisory. This avoids making an LLM the sole safety authority. The included policy catalogue is illustrative and requires organisation-specific approval.

## 3. User Interface Design

The Streamlit dashboard supports transcript upload, audit execution, conversation and violation metrics, severity filtering, a policy catalogue and CSV export of findings. A standard-library HTTP API also supports health checks, transcript-audit POST requests and audit-history retrieval.

## 4. System Architecture & Technical Approach

The modular pipeline consists of ingestion, speaker normalisation, policy evaluation, optional AI analysis, finding aggregation, SQLite persistence and dashboard presentation. Python is used for the audit logic; Streamlit provides a rapid operator interface; SQLite provides a portable local store; Pytest validates invariants. The optional AI adapter uses an OpenAI-compatible chat-completions endpoint configured through environment variables.

## 5. Invariants, Concurrency & Edge Conditions

The tests verify one result per input conversation, agent-only deterministic screening, required finding fields, allowed severity values, malformed-input rejection and idempotent persistence for repeated conversation IDs. Duplicate rule/evidence findings are collapsed. SQLite write-ahead logging and a uniqueness constraint on conversation ID support local concurrent access; this prototype does not claim distributed exactly-once processing.

## 6. Empirical Benchmarks & Performance Metrics

Run `python -m benchmarks.benchmark --count 10000` on the submission machine and insert the observed output here: Python version, OS/platform, workload count, elapsed seconds, average milliseconds per conversation and conversations per second. The synthetic in-process benchmark excludes storage, network/LLM calls and speech-to-text. Report labelled-dataset precision, recall, false-positive rate and false-negative rate only after manually labelling a representative evaluation set. **No benchmark values are pre-filled or fabricated.**

## 7. Trade-Off Analysis & Scalability Limits

The prototype prioritises a simple, inspectable local deployment over distributed infrastructure. Regex rules are fast and explainable but cannot reliably understand every paraphrase or context. Optional AI analysis can add contextual coverage but introduces cost, latency, provider dependency and privacy risks. The included HTTP ingestion API processes requests synchronously and uses SQLite; it is a local prototype, not a horizontally scaled production service. At 10× throughput, likely bottlenecks include synchronous request processing, SQLite writes and synchronous LLM requests. A production design would add a durable queue, horizontally scaled workers, batched/asynchronous provider calls, managed storage, caching, observability and dead-letter handling. The 100,000-calls/day requirement is a target context, not a demonstrated capacity claim.

## 8. AI Assistance Audit Log

AI coding assistance was used to draft and review implementation. During development, a first-pass keyword-matching approach for credential phrases risked flagging a benign warning such as “Never share your password.” A regression test exposed the false-positive risk; the rule was narrowed with negation-context handling and the safe-warning test was added. All generated code and benchmark outputs must be reviewed and reproduced by the candidate before submission.

**Word count:** Under the 800-word limit, excluding the header and candidate metadata.
