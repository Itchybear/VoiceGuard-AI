from __future__ import annotations
from collections import defaultdict
from .models import AuditResult, Finding
from .policy_engine import evaluate_agent_text, needs_financial_disclaimer
from .ai_analyzer import AIAnalyzer

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}

def audit_conversations(utterances, ai_analyzer: AIAnalyzer | None = None) -> list[AuditResult]:
    grouped = defaultdict(list)
    for u in utterances:
        grouped[u.conversation_id].append(u)
    results = []
    for cid, turns in grouped.items():
        raw_findings = []
        agent_turns = [t for t in turns if t.speaker in {"agent", "assistant", "bot"}]
        for turn in agent_turns:
            raw_findings.extend(evaluate_agent_text(turn.text))
        combined_agent_text = " ".join(t.text for t in agent_turns)
        if needs_financial_disclaimer(combined_agent_text):
            raw_findings.append({
                "rule_id": "DISC-001",
                "category": "Missing financial disclaimer",
                "severity": "medium",
                "evidence": combined_agent_text[:200],
                "explanation": "The agent made an investment recommendation without a recognised financial disclaimer in the conversation.",
                "source": "rule",
            })
        if ai_analyzer and ai_analyzer.enabled:
            llm_input = [{"speaker": t.speaker, "text": t.text} for t in turns]
            raw_findings.extend(ai_analyzer.analyse(cid, llm_input))
        # Deduplicate repeated same rule/evidence within a conversation.
        unique = {}
        for item in raw_findings:
            key = (item["rule_id"], item["evidence"])
            unique[key] = item
        findings = [Finding(**x) for x in unique.values()]
        findings.sort(key=lambda f: (SEVERITY_ORDER.get(f.severity, 9), f.rule_id))
        results.append(AuditResult(cid, "flagged" if findings else "passed", findings, len(turns)))
    return results
