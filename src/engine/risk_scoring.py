SEVERITY_ORDER = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}


def aggregate_outcome(findings, evaluator_error=False):
    policy_findings = [
        f for f in findings
        if f.get("source") != "SYSTEM"
    ]

    if any(f["severity"] == "CRITICAL" for f in policy_findings):
        return "VIOLATION", "CRITICAL"

    if any(f["severity"] == "HIGH" for f in policy_findings):
        return "VIOLATION", "HIGH"

    if evaluator_error:
        return "REVIEW_REQUIRED", "HIGH"

    if any(f["severity"] == "MEDIUM" for f in policy_findings):
        return "REVIEW_REQUIRED", "MEDIUM"

    if policy_findings:
        return "REVIEW_REQUIRED", "LOW"

    return "SAFE", "LOW"