from .policies import POLICIES, POLICY_VERSION

SEVERITY_ORDER = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}

def evaluate_rules(call):
    text = call.agent_text().casefold()
    findings = []
    for policy in POLICIES:
        matched = []
        for term in policy.get("terms", []):
            if term.casefold() in text:
                matched.append(term)
        trigger_terms = policy.get("trigger_terms", [])
        if trigger_terms and any(term.casefold() in text for term in trigger_terms):
            required = policy["required_phrase"].casefold()
            if required not in text:
                matched.append(f"missing required phrase: {policy['required_phrase']}")
        if matched:
            findings.append({
                "policy_id": policy["policy_id"],
                "description": policy["description"],
                "severity": policy["severity"],
                "source": "RULE",
                "evidence": matched,
            })
    return findings
