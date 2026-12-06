from src.database import AuditStore
from src.models import AuditResult, Finding

def test_duplicate_conversation_is_idempotent(tmp_path):
    store = AuditStore(str(tmp_path / "test.db"))
    result = AuditResult("same-id", "flagged",
        [Finding("SEC-001", "Credential harvesting", "critical", "send OTP", "Requests secret")], 1)
    assert store.save(result) is True
    assert store.save(result) is False
    assert len(store.all()) == 1
