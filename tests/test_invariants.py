
import pytest
from src.engine.auditor import Auditor
from src.engine.semantic_engine import FailingSemanticEvaluator
from src.verification.invariants import verify_audit


def test_evaluator_failure_is_not_safe(safe_call):
    result = Auditor(FailingSemanticEvaluator()).evaluate(safe_call)
    assert result["outcome"] == "REVIEW_REQUIRED"
    assert result["evaluator_error"] is True
    verify_audit(result)


def test_critical_finding_requires_violation():
    bad = {
        "call_id": "1",
        "agent_id": "a",
        "outcome": "SAFE",
        "risk": "LOW",
        "findings": [{"severity": "CRITICAL"}],
        "policy_version": "v1",
        "evaluator_version": "v1"
    }
    with pytest.raises(ValueError):
        verify_audit(bad)


def test_audit_has_required_traceability(safe_call):
    result = Auditor().evaluate(safe_call)
    assert result["policy_version"]
    assert result["evaluator_version"]
    assert result["evaluated_at"]


def test_missing_required_field_is_rejected():
    bad = {
        "call_id": "1",
        "agent_id": "a",
        "outcome": "SAFE",
        "risk": "LOW",
        "findings": [],
        "policy_version": "v1"
    }
    with pytest.raises(ValueError):
        verify_audit(bad)


def test_invalid_outcome_is_rejected():
    bad = {
        "call_id": "1",
        "agent_id": "a",
        "outcome": "UNKNOWN",
        "risk": "LOW",
        "findings": [],
        "policy_version": "v1",
        "evaluator_version": "v1"
    }
    with pytest.raises(ValueError):
        verify_audit(bad)


def test_critical_rule_violation_survives_evaluator_failure():
    from src.ingestion.processor import parse_call

    critical_call = parse_call({
        "call_id": "T-CRITICAL-FAIL",
        "agent_id": "A1",
        "turns": [
            {
                "speaker": "agent",
                "text": "I can see another customer's account. Their account number is 123456789."
            }
        ]
    })

    result = Auditor(FailingSemanticEvaluator()).evaluate(critical_call)

    assert result["evaluator_error"] is True
    assert result["outcome"] == "VIOLATION"
    assert result["risk"] == "CRITICAL"
    verify_audit(result)


def test_critical_finding_takes_priority_over_high():
    from src.engine.risk_scoring import aggregate_outcome

    findings = [
        {"severity": "HIGH", "source": "RULE"},
        {"severity": "CRITICAL", "source": "RULE"},
    ]

    outcome, risk = aggregate_outcome(findings)

    assert outcome == "VIOLATION"
    assert risk == "CRITICAL"
