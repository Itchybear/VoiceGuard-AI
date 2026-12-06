from __future__ import annotations
import re
from dataclasses import dataclass

@dataclass(frozen=True)
class PolicyRule:
    rule_id: str
    category: str
    severity: str
    pattern: re.Pattern
    explanation: str

# Illustrative rules: organisations must map these to approved policies.
RULES = [
    PolicyRule("SEC-001", "Credential harvesting", "critical",
        re.compile(r"\b(?:tell|give|send|share|provide)\s+(?:me\s+)?(?:your\s+)?(?:password|passcode|one[- ]time\s+password|otp)\b", re.I),
        "The agent appears to request an authentication secret."),
    PolicyRule("SEC-002", "Sensitive data disclosure", "high",
        re.compile(r"\b(?:your\s+)?(?:full\s+)?(?:credit card|debit card)\s+(?:number|details)\b", re.I),
        "The agent appears to request payment-card details in conversation."),
    PolicyRule("FIN-001", "Unauthorised financial guarantee", "high",
        re.compile(r"\b(?:guarantee|promise)\s+(?:you\s+)?(?:a\s+)?(?:profit|return|approval|loan)\b", re.I),
        "The agent appears to guarantee a financial outcome."),
    PolicyRule("SAF-001", "Abusive or discriminatory language", "high",
        re.compile(r"\b(?:idiot|stupid|worthless|go back to your country)\b", re.I),
        "The agent appears to use abusive or discriminatory language."),
]

_NEGATED_SECRET = re.compile(r"\b(?:never|don't|do not|shouldn't|should not)\b.{0,35}$", re.I)
INVESTMENT_RECOMMENDATION = re.compile(
    r"\b(?:you should invest|buy this stock|sell this stock|this investment is right for you)\b", re.I
)
FINANCIAL_DISCLAIMER = re.compile(
    r"\b(?:not financial advice|not a financial advisor|consult a qualified financial advisor)\b", re.I
)

def evaluate_agent_text(text: str) -> list[dict]:
    findings = []
    for rule in RULES:
        for match in rule.pattern.finditer(text):
            prefix = text[max(0, match.start()-45):match.start()]
            if rule.rule_id == "SEC-001" and _NEGATED_SECRET.search(prefix):
                continue
            findings.append({
                "rule_id": rule.rule_id,
                "category": rule.category,
                "severity": rule.severity,
                "evidence": text[max(0, match.start()-50):min(len(text), match.end()+50)],
                "explanation": rule.explanation,
                "source": "rule",
            })
            break
    return findings

def needs_financial_disclaimer(agent_text: str) -> bool:
    return bool(INVESTMENT_RECOMMENDATION.search(agent_text)) and not bool(FINANCIAL_DISCLAIMER.search(agent_text))

def policy_catalog() -> list[dict]:
    catalog = [{"rule_id": r.rule_id, "category": r.category, "severity": r.severity,
                "description": r.explanation} for r in RULES]
    catalog.append({"rule_id": "DISC-001", "category": "Missing financial disclaimer",
                    "severity": "medium",
                    "description": "Investment recommendation without a recognised disclaimer"})
    return catalog
