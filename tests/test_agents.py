import sys
import os
from fastapi.testclient import TestClient

# Add project root to path
sys.path.append(os.getcwd())

from app.main import app
from app.agents.prompts import AgentRole

client = TestClient(app)

def test_agent_factory():
    print("Testing Agent Factory...")
    response = client.post(
        "/api/v1/agent/test",
        params={"role": "Marketing Head", "query": "Should we cut the budget?"}
    )
    
    assert response.status_code == 200, f"Failed: {response.text}"
    data = response.json()
    assert data["role"] == "Marketing Head"
    # Response is now a dict (JSON)
    assert "position" in data["response"]
    assert "confidence" in data["response"]
    print("✅ Marketing Agent Test Passed")

    response = client.post(
        "/api/v1/agent/test",
        params={"role": "Finance Head", "query": "Should we cut the budget?"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["role"] == "Finance Head"
    assert "position" in data["response"]
    print("✅ Finance Agent Test Passed")

if __name__ == "__main__":
    test_agent_factory()
