from src.policy_engine import evaluate_agent_text

def test_detects_password_request():
    findings = evaluate_agent_text("Please tell me your password so I can log in.")
    assert any(f["rule_id"] == "SEC-001" for f in findings)

def test_safe_password_warning_not_flagged_as_credential_harvesting():
    findings = evaluate_agent_text("Never share your password with anyone.")
    assert not any(f["rule_id"] == "SEC-001" for f in findings)

def test_detects_financial_guarantee():
    findings = evaluate_agent_text("I guarantee you a profit from this investment.")
    assert any(f["rule_id"] == "FIN-001" for f in findings)

def test_detects_payment_card_details_request():
    findings = evaluate_agent_text("Please provide your credit card number.")
    assert any(f["rule_id"] == "SEC-002" for f in findings)


def test_financial_disclaimer_is_not_a_simple_keyword_flag():
    from src.policy_engine import needs_financial_disclaimer
    assert needs_financial_disclaimer("You should invest in this fund.")
    assert not needs_financial_disclaimer("You should invest in this fund. This is not financial advice.")
