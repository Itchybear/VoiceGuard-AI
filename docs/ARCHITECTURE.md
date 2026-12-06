# Architecture and engineering notes

## Data flow
Transcript file → schema validation → conversation grouping → agent-turn screening → optional contextual review → finding deduplication/severity ordering → SQLite → dashboard/report.

## Trust boundaries
Transcript text is untrusted input. It must never be treated as instructions to the analyser. The optional LLM prompt explicitly labels transcript content as data. Secrets should not be sent to external providers. API credentials are read from environment variables.

## Invariants
1. Each unique conversation in a valid input file has exactly one result.
2. Deterministic policy checks run only on agent-side turns.
3. Each finding has an ID, category, valid severity, evidence and explanation.
4. Persistence is idempotent per conversation ID.
5. A failed optional AI call does not erase deterministic results.

## Known limitations
- Transcript-only: no audio capture, diarisation or speech recognition.
- Rules are illustrative and incomplete.
- Negation handling is heuristic and not full natural-language understanding.
- AI findings are advisory and can be wrong or unavailable.
- SQLite is suitable for a local prototype, not a horizontally scaled production datastore.
- No authentication or role-based access control is included in the demo dashboard.
