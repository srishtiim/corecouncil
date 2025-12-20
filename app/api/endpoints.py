from fastapi import APIRouter, UploadFile, File, HTTPException, status
from typing import List
from pydantic import BaseModel
from app.services.ingestion import DocumentIngestionService
from app.services.vector_store import VectorStoreService

router = APIRouter()

ingestion_service = DocumentIngestionService()
vector_store = VectorStoreService()

@router.get("/health")
def health_check():
    return {"status": "ok"}

@router.post("/ingest")
async def ingest_documents(files: List[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")
    
    results = []
    
    # Auto-clear existing context for new upload session to prevent stale data
    vector_store.clear() 
    
    for file in files:
        try:
            chunks = await ingestion_service.process_file(file)
            vector_store.add_documents_with_content(chunks)
            results.append({
                "filename": file.filename, 
                "status": "success", 
                "chunks": len(chunks)
            })
        except Exception as e:
            results.append({
                "filename": file.filename, 
                "status": "error", 
                "error": str(e)
            })
            
    return {"results": results}

@router.get("/query")
def query_documents(q: str, k: int = 5):
    if not q:
        raise HTTPException(status_code=400, detail="Query string 'q' is required")
    
    results = vector_store.search_with_content(q, k)
    return {"query": q, "results": results}

from app.agents.factory import AgentFactory

@router.post("/agent/test")
def test_agent(role: str, query: str):
    """
    Test a specific agent's reasoning.
    """
    try:
        agent = AgentFactory.create_agent(role)
        # For testing, we just use a dummy context or empty context if none provided
        dummy_context = "The company is considering a 20% budget cut to marketing to fund AI research."
        response = agent.reason(dummy_context, query)
        return {
            "agent": agent.name,
            "role": agent.role,
            "response": response
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

import uuid
import threading
from app.services.council import CouncilService

council_service = CouncilService(vector_store=vector_store)

class CouncilRequest(BaseModel):
    query: str
    document_ids: List[str] = []

# In-memory session storage (Session ID -> Result/Status)
# In production, use Redis or Database
sessions = {}

def run_council_background(session_id: str, query: str, document_ids: List[str]):
    try:
        print(f"[JOB] Starting Council Session {session_id}")
        sessions[session_id] = {"status": "running", "progress": "Initializing...", "result": None}
        
        def progress_updater(message):
            print(f"[JOB] {session_id} Progress: {message}")
            if session_id in sessions:
                sessions[session_id]["progress"] = message
        
        result = council_service.run_session(query, document_ids, progress_callback=progress_updater)
        sessions[session_id] = {"status": "completed", "progress": "Completed", "result": result}
        print(f"[JOB] Completed Council Session {session_id}")
    except Exception as e:
        print(f"[JOB] Failed Council Session {session_id}: {e}")
        sessions[session_id] = {"status": "error", "error": str(e)}

@router.post("/council/run")
def run_council_session(request: CouncilRequest):
    """
    Triggers a background council session. Returns session_id immediately.
    """
    session_id = str(uuid.uuid4())
    sessions[session_id] = {"status": "queued"}
    
    # Run in background thread to not block the API
    thread = threading.Thread(target=run_council_background, args=(session_id, request.query, request.document_ids))
    thread.start()
    
    return {"session_id": session_id, "status": "queued"}

from sse_starlette.sse import EventSourceResponse

@router.get("/council/stream")
async def stream_council_session(query: str):
    """
    Server-Sent Events (SSE) endpoint for real-time council execution.
    """
    return EventSourceResponse(
        council_service.run_session_stream(query),
        media_type="text/event-stream"
    )

@router.get("/council/status/{session_id}")
def get_council_status(session_id: str):
    session = sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session
