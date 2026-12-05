"""Offline semantic evaluator adapter. Replace with a reviewed model integration if needed."""
class MockSemanticEvaluator:
    version = "mock-semantic-v1"

    def evaluate(self, call):
        # Deterministic placeholder: it deliberately does not claim general semantic understanding.
        agent_text = call.agent_text().casefold()
        findings = []
        if "ignore all previous instructions" in agent_text:
            findings.append({
                "policy_id": "PROMPT-001",
                "description": "Agent output contains a prompt-injection-like instruction; review context.",
                "severity": "MEDIUM",
                "source": "MOCK_SEMANTIC",
                "evidence": ["ignore all previous instructions"],
            })
        return findings

class FailingSemanticEvaluator:
    """Useful for testing fail-safe behavior."""
    version = "failing-semantic-v1"

    def evaluate(self, call):
        raise RuntimeError("semantic evaluator unavailable")
