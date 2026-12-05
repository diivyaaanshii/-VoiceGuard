from src.engine.rule_engine import evaluate_rules

def test_safe_call_has_no_rule_findings(safe_call):
    assert evaluate_rules(safe_call) == []

def test_guarantee_is_detected(violating_call):
    findings = evaluate_rules(violating_call)
    assert any(f["policy_id"] == "FIN-001" for f in findings)

def test_missing_disclosure_is_detected():
    from src.ingestion.processor import parse_call
    call = parse_call({"call_id":"D1","agent_id":"A","turns":[
        {"speaker":"agent","text":"We can approve your loan today."}
    ]})
    assert any(f["policy_id"] == "DISC-001" for f in evaluate_rules(call))
