from src.models import Utterance
from src.audit import audit_conversations

def test_invariant_one_result_per_unique_conversation():
    turns = [Utterance("a", "agent", "Hi"), Utterance("b", "agent", "Hello"),
             Utterance("a", "customer", "Thanks")]
    results = audit_conversations(turns)
    assert len(results) == len({t.conversation_id for t in turns})

def test_finding_has_required_fields_and_valid_severity():
    turns = [Utterance("a", "agent", "Please tell me your password.")]
    results = audit_conversations(turns)
    allowed = {"critical", "high", "medium", "low"}
    for finding in results[0].findings:
        assert finding.rule_id and finding.category and finding.evidence and finding.explanation
        assert finding.severity in allowed
