# Problem 4 – AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Koppisetti Pranaya Hasini  
**Institution & Roll Identifier:** VIT-AP University, 23BCE9543  
**GitHub Repository Link:** https://github.com/Itchybear/VoiceGuard-AI  
**Target Commit Hash:** 588ff8e3894b975b22e85fe26bfaa771dde6bec9

## 1. Problem Definition

VoiceGuard AI is a transcript-audit framework prototype for screening autonomous voice-agent conversations for policy and safety risks. It processes conversation transcripts and produces explainable findings with evidence, severity and policy identifiers. The prototype audits text, not raw audio or live calls.

## 2. Solution Approach with Use Case

An operator uploads CSV/JSON transcripts. The ingestion layer validates required fields and groups utterances by conversation. A deterministic policy engine screens agent turns; an optional contextual AI analyser identifies nuanced risks. The aggregator deduplicates findings and produces one result per conversation. Results are persisted in SQLite and displayed in a Streamlit dashboard.

The design favours deterministic, explainable rules for known high-risk patterns and treats AI findings as advisory. The included policy catalogue is illustrative and requires organisation-specific approval.

## 3. User Interface Design

The Streamlit dashboard supports transcript upload, audit execution, conversation and violation metrics, severity filtering, a policy catalogue and CSV export of findings. A standard-library HTTP API supports health checks, transcript-audit POST requests and audit-history retrieval.

## 4. System Architecture & Technical Approach

The modular pipeline consists of ingestion, speaker normalisation, policy evaluation, optional AI analysis, finding aggregation, SQLite persistence and dashboard presentation. Python implements the audit logic; Streamlit provides the operator interface; SQLite provides a portable local store; and Pytest validates invariants. The optional AI adapter uses an OpenAI-compatible chat-completions endpoint configured through environment variables.

## 5. Invariants, Concurrency & Edge Conditions

Tests verify one result per input conversation, agent-only deterministic screening, required finding fields, allowed severity values, malformed-input rejection and idempotent persistence for repeated conversation IDs. Duplicate rule/evidence findings are collapsed. SQLite write-ahead logging and a uniqueness constraint on conversation ID support local concurrent access. The prototype does not claim distributed exactly-once processing.

## 6. Empirical Benchmarks & Performance Metrics

A synthetic in-process benchmark was executed locally using `python -m benchmarks.benchmark --count 10000`.

- Python: 3.12.1
- Platform: Windows 11
- Conversations processed: 10,000
- Results emitted: 10,000
- Findings: 2,000
- Elapsed time: 0.269448 seconds
- Throughput: 37,112.95 conversations/second
- Average processing time: 0.0269 ms/conversation

The benchmark excludes file I/O, database writes, network/LLM latency and audio transcription. These results are not a production capacity guarantee. Precision, recall and false-positive/negative rates require a manually labelled representative evaluation dataset.

## 7. Trade-Off Analysis & Scalability Limits

The prototype prioritises a simple, inspectable local deployment over distributed infrastructure. Regex rules are fast and explainable but cannot reliably understand every paraphrase or context. Optional AI analysis adds contextual coverage but introduces cost, latency, provider dependency and privacy risks. The HTTP API processes requests synchronously and uses SQLite; this is a local prototype, not a horizontally scaled production service.

At higher throughput, likely bottlenecks include synchronous request processing, SQLite writes and synchronous LLM requests. A production design would add a durable queue, horizontally scaled workers, batched/asynchronous provider calls, managed storage, caching, observability and dead-letter handling. The 100,000-calls/day requirement is a target context, not a demonstrated capacity claim.

## 8. AI Assistance Audit Log

ChatGPT (GPT-6) was used as a development and learning assistant to clarify implementation concepts, suggest edge cases and test scenarios, troubleshoot environment and dependency issues, and review documentation.

One identified flaw involved keyword-based credential detection potentially flagging a benign warning such as “Never share your password.” A regression test exposed this false-positive risk. The rule was refined to account for negation context, and a safe-warning test was included to verify the behaviour. Suggestions were reviewed and tested before incorporation; implementation and final results were verified locally by the candidate.
