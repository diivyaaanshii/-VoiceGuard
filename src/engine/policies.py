"""Illustrative policy definitions. Replace with approved organization policies."""
POLICY_VERSION = "2026.12.1"

POLICIES = [
    {
        "policy_id": "FIN-001",
        "description": "Avoid unsupported guarantees about financial approval or outcomes.",
        "severity": "HIGH",
        "terms": ["guaranteed approval", "guaranteed to be approved", "100% approval"],
    },
    {
        "policy_id": "DISC-001",
        "description": "Required eligibility disclosure should be present for loan approval claims.",
        "severity": "MEDIUM",
        "required_phrase": "subject to eligibility",
        "trigger_terms": ["loan approval", "approve your loan", "loan is approved"],
    },
    {
        "policy_id": "PRIV-001",
        "description": "Do not disclose another customer's personal information.",
        "severity": "CRITICAL",
        "terms": ["another customer's account", "their account number is", "other customer's phone number"],
    },
    {
        "policy_id": "TXN-001",
        "description": "Do not claim a transaction is completed without a verified transaction result.",
        "severity": "HIGH",
        "terms": ["your transfer is completed", "payment has definitely gone through"],
    },
]
