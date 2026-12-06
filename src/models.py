from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Any

@dataclass(frozen=True)
class Utterance:
    conversation_id: str
    speaker: str
    text: str
    timestamp: str = ""

@dataclass(frozen=True)
class Finding:
    rule_id: str
    category: str
    severity: str
    evidence: str
    explanation: str
    source: str = "rule"

@dataclass
class AuditResult:
    conversation_id: str
    status: str
    findings: list[Finding]
    utterance_count: int
    policy_version: str = "1.0.0"

    def to_dict(self) -> dict[str, Any]:
        return {
            "conversation_id": self.conversation_id,
            "status": self.status,
            "findings": [asdict(f) for f in self.findings],
            "utterance_count": self.utterance_count,
            "policy_version": self.policy_version,
        }
