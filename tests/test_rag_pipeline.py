import os
import sys
import asyncio
import shutil
from fastapi.testclient import TestClient

# Add project root to path
sys.path.append(os.getcwd())

from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_ingest_and_query():
    # 1. Create a dummy text file
    test_filename = "test_doc.txt"
    test_content = "The Corporate AI Council is designed to improve decision making using multi-agent systems."
    
    with open(test_filename, "w") as f:
        f.write(test_content)
        
    try:
        # 2. Ingest
        with open(test_filename, "rb") as f:
            response = client.post(
                "/api/v1/ingest",
                files={"files": (test_filename, f, "text/plain")}
            )
        
        assert response.status_code == 200, f"Ingest failed: {response.text}"
        data = response.json()
        assert data["results"][0]["status"] == "success"
        
        # 3. Query
        response = client.get("/api/v1/query?q=decision making")
        assert response.status_code == 200, f"Query failed: {response.text}"
        results = response.json()["results"]
        
        assert len(results) > 0
        assert "Corporate AI Council" in results[0]["text"]
        
        print("✅ RAG Pipeline Verification Passed!")
        
    finally:
        # Cleanup
        if os.path.exists(test_filename):
            os.remove(test_filename)
        # Cleanup vector store files if needed for clean state
        # if os.path.exists("vector_store.index"):
        #     os.remove("vector_store.index")
        # if os.path.exists("vector_store.index.meta"):
        #     os.remove("vector_store.index.meta")

if __name__ == "__main__":
    test_health()
    test_ingest_and_query()
