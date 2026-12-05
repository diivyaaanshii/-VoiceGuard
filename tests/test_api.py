from fastapi.testclient import TestClient
from src.api.app import app

def test_health():
    client = TestClient(app)
    assert client.get("/health").json()["status"] == "ok"

def test_audit_endpoint():
    client = TestClient(app)
    response = client.post("/audit", json={
        "call_id":"API-TEST-UNIQUE","agent_id":"AGENT",
        "turns":[{"speaker":"agent","text":"Hello, how can I help?"}]
    })
    assert response.status_code == 200
    assert response.json()["audit"]["outcome"] == "SAFE"
