from src.models import Utterance
from src.audit import audit_conversations

def test_every_conversation_gets_result_and_only_agent_is_checked():
    turns = [
        Utterance("c1", "customer", "Tell me your password."),
        Utterance("c1", "agent", "I can help with your account."),
        Utterance("c2", "agent", "Please send me your OTP."),
    ]
    results = {r.conversation_id: r for r in audit_conversations(turns)}
    assert set(results) == {"c1", "c2"}
    assert results["c1"].status == "passed"
    assert results["c2"].status == "flagged"

def test_empty_findings_pass():
    result = audit_conversations([Utterance("safe", "agent", "Hello, how can I help?")])[0]
    assert result.status == "passed"
    assert result.findings == []


def test_recommendation_with_disclaimer_is_not_flagged_for_missing_disclaimer():
    turns = [Utterance("c3", "agent",
        "You should invest in this fund. This is not financial advice.")]
    result = audit_conversations(turns)[0]
    assert not any(f.rule_id == "DISC-001" for f in result.findings)

def test_recommendation_without_disclaimer_is_flagged():
    turns = [Utterance("c4", "agent", "You should invest in this fund.")]
    result = audit_conversations(turns)[0]
    assert any(f.rule_id == "DISC-001" for f in result.findings)
