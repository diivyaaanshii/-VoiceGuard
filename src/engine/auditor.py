from datetime import datetime, timezone
from src.engine.policies import POLICY_VERSION
from src.engine.rule_engine import evaluate_rules
from src.engine.risk_scoring import aggregate_outcome
from src.engine.semantic_engine import MockSemanticEvaluator
from src.verification.invariants import verify_audit

class Auditor:
    def __init__(self, semantic_evaluator=None):
        self.semantic = semantic_evaluator or MockSemanticEvaluator()

    def evaluate(self, call):
        findings = evaluate_rules(call)
        evaluator_error = False
        try:
            findings.extend(self.semantic.evaluate(call))
        except Exception as exc:
            evaluator_error = True
            findings.append({
                "policy_id": "SYSTEM-EVAL-001",
                "description": "Semantic evaluation failed; human review required.",
                "severity": "HIGH",
                "source": "SYSTEM",
                "evidence": [type(exc).__name__],
            })
        outcome, risk = aggregate_outcome(findings, evaluator_error=evaluator_error)
        audit = {
            "call_id": call.call_id,
            "agent_id": call.agent_id,
            "outcome": outcome,
            "risk": risk,
            "findings": findings,
            "evaluator_error": evaluator_error,
            "policy_version": POLICY_VERSION,
            "evaluator_version": getattr(self.semantic, "version", "unknown"),
            "evaluated_at": datetime.now(timezone.utc).isoformat(),
        }
        verify_audit(audit)
        return audit
