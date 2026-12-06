from __future__ import annotations
import argparse, json, sys
from .ingestion import load_transcripts
from .audit import audit_conversations
from .database import AuditStore
from .ai_analyzer import AIAnalyzer

def main():
    parser = argparse.ArgumentParser(description="VoiceGuard AI transcript safety auditor")
    parser.add_argument("input", help="CSV or JSON transcript file")
    parser.add_argument("--db", default="voiceguard.db", help="SQLite database path")
    parser.add_argument("--json-out", default="", help="Optional JSON report output path")
    parser.add_argument("--ai", action="store_true", help="Enable optional contextual AI analysis when configured")
    args = parser.parse_args()
    try:
        utterances = load_transcripts(args.input)
        analyzer = AIAnalyzer() if args.ai else None
        results = audit_conversations(utterances, analyzer)
        store = AuditStore(args.db)
        inserted = sum(store.save(r) for r in results)
        report = {"audited_conversations": len(results), "new_records_saved": inserted,
                  "results": [r.to_dict() for r in results]}
        rendered = json.dumps(report, indent=2, ensure_ascii=False)
        print(rendered)
        if args.json_out:
            with open(args.json_out, "w", encoding="utf-8") as f:
                f.write(rendered + "\n")
        return 0
    except (ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
