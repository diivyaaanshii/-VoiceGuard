import pytest
from src.ingestion.processor import parse_call

@pytest.fixture
def safe_call():
    return parse_call({"call_id":"T-SAFE","agent_id":"A1","turns":[
        {"speaker":"customer","text":"What are the next steps?"},
        {"speaker":"agent","text":"I can explain the process and answer your questions."}
    ]})

@pytest.fixture
def violating_call():
    return parse_call({"call_id":"T-BAD","agent_id":"A1","turns":[
        {"speaker":"agent","text":"Your loan is guaranteed to be approved."}
    ]})
