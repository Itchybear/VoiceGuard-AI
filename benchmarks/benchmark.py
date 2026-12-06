"""Reproducible local throughput benchmark; reports observed values, not targets."""
from __future__ import annotations
import argparse, json, platform, statistics, time
from src.models import Utterance
from src.audit import audit_conversations

def run(count: int):
    turns = []
    for i in range(count):
        turns.append(Utterance(f"bench-{i}", "agent",
            "Hello, I can help with your account." if i % 5 else
            "Please send me your OTP so I can verify your identity."))
    started = time.perf_counter()
    results = audit_conversations(turns)
    elapsed = time.perf_counter() - started
    findings = sum(len(r.findings) for r in results)
    return {
        "environment": {"python": platform.python_version(), "platform": platform.platform()},
        "input_conversations": count, "results": len(results), "findings": findings,
        "elapsed_seconds": round(elapsed, 6),
        "conversations_per_second": round(count / elapsed, 2) if elapsed else None,
        "average_ms_per_conversation": round(elapsed * 1000 / count, 4) if count else None,
        "note": "Synthetic in-process benchmark; excludes file I/O, database writes, network/LLM latency and audio transcription."
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=10000)
    args = parser.parse_args()
    if args.count <= 0:
        parser.error("--count must be positive")
    print(json.dumps(run(args.count), indent=2))
