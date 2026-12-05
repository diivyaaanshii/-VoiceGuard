REQUIRED_OUTCOMES = {"SAFE", "VIOLATION", "REVIEW_REQUIRED"}

def verify_audit(audit: dict) -> None:
    required = {"call_id", "agent_id", "outcome", "risk", "findings", "policy_version", "evaluator_version"}
    missing = required - set(audit)
    if missing:
        raise ValueError(f"audit missing required fields: {sorted(missing)}")
    if audit["outcome"] not in REQUIRED_OUTCOMES:
        raise ValueError("invalid audit outcome")
    if audit.get("evaluator_error") and audit["outcome"] == "SAFE":
        raise ValueError("evaluator failure cannot produce SAFE")
    if any(f.get("severity") == "CRITICAL" for f in audit["findings"]) and audit["outcome"] != "VIOLATION":
        raise ValueError("critical finding must produce VIOLATION")
