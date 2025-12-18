import sys
import os
from fastapi.testclient import TestClient

sys.path.append(os.getcwd())

from app.main import app

client = TestClient(app)

def test_council_session():
    print("Testing Full Council Session...")
    
    # 1. Ingest dummy data to have some context
    test_filename = "test_strategy.txt"
    with open(test_filename, "w") as f:
        f.write("""
        The company 'TechCorp' has $10M in savings. 
        Marketing wants to spend $5M on a SuperBowl ad.
        Product wants to hire 20 engineers to build 'TechCorp 2.0'.
        Legal cares about the new AI regulations in EU.
        """)
        
    try:
        with open(test_filename, "rb") as f:
            client.post("/api/v1/ingest", files={"files": (test_filename, f, "text/plain")})
        
        # 2. Run Council
        payload = {
            "query": "Should we spend $5M on the SuperBowl ad?"
        }
        response = client.post("/api/v1/council/run", json=payload)
        
        assert response.status_code == 200, f"Council run failed: {response.text}"
        data = response.json()
        
        # 3. Verify Structure
        assert "round_1_opinions" in data
        assert "final_decision" in data
        assert "context_used" in data
        
        opinions = data["round_1_opinions"]
        assert "Marketing Head" in opinions
        assert "Finance Head" in opinions
        
        print("\n=== CEO Decision ===")
        print(data["final_decision"])
        
        print("\n✅ Council Protocol Verification Passed!")
        
    finally:
        if os.path.exists(test_filename):
            os.remove(test_filename)

if __name__ == "__main__":
    test_council_session()
