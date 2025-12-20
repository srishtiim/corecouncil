import asyncio
import json
from typing import List, Dict
from app.agents.factory import AgentFactory
from app.agents.prompts import AgentRole
from app.services.vector_store import VectorStoreService

class CouncilService:
    def __init__(self, vector_store: VectorStoreService = None):
        self.vector_store = vector_store or VectorStoreService()
        self.agents = AgentFactory.create_council()

    async def run_session_stream(self, query: str, document_ids: List[str] = None):
        """
        Async Generator for SSE.
        Yields events: 'status', 'token', 'result'.
        """
        # 1. Retrieve Context (Async wrapper)
        yield {"event": "status", "data": "Retrieving context..."}
        
        # Run vector search in thread to avoid blocking event loop
        context_results = await asyncio.to_thread(
            self.vector_store.search_with_content, query, k=3
        )
        context_text = "\n\n".join([r["text"] for r in context_results])
        
        # Hard limit to prevent context overflow (2048 token limit)
        # We need to reserve ~1000 tokens for output.
        # 3000 chars ~= 750 tokens. + System Prompt (~200) = ~950 input tokens.
        # Leaves ~1100 tokens for generation (safe for single agent).
        if len(context_text) > 3000:
            context_text = context_text[:3000] + "...(truncated)"
        
        # 2. Round 1: Independent Reasoning
        round_1_outputs = {}
        
        # Note: Local LLM is GPU-bound, so we run agents sequentially in the stream
        # for maximum inference speed, but the architecture allows for parallel dispatch
        # if the backend (e.g. Groq) supported it.
        
        for agent in self.agents:
            if agent.role != AgentRole.CEO:
                yield {"event": "status", "data": f"{agent.role.value} thinking..."}
                
                # Verify calling convention
                full_response = ""
                # Stream tokens
                for token in agent.stream_reason(context_text, query):
                    full_response += token
                    # Yield token event
                    yield {
                        "event": "token", 
                        "data": json.dumps({"role": agent.role.value, "token": token})
                    }
                
                # Parse JSON result for internal state
                # We need to clean the text to ensure it's valid JSON
                parsed, error = agent._parse_json(full_response)
                if not parsed:
                    # Fallback if streaming failed to produce valid JSON
                    parsed = {
                        "position": "Analysis failed",
                        "confidence": 0.0,
                        "arguments": [f"Error parsing output: {error}"],
                        "evidence": []
                    }
                
                round_1_outputs[agent.role.value] = parsed
                # Yield agent completion
                yield {
                    "event": "agent_complete",
                    "data": json.dumps({"role": agent.role.value, "data": parsed})
                }

        # 3. Round 3: CEO Synthesis
        yield {"event": "status", "data": "CEO synthesizing final decision..."}
        ceo_agent = next(a for a in self.agents if a.role == AgentRole.CEO)
        
        debate_summary = "Council Opinions:\n"
        for role, opinion_data in round_1_outputs.items():
            # Handle dictionary vs string match
            opinion_text = json.dumps(opinion_data) if isinstance(opinion_data, dict) else str(opinion_data)
            debate_summary += f"--- {role} ---\n{opinion_text}\n\n"
            
        full_ceo_context = f"""
Original Context:
{context_text[:1500] + "...(truncated)" if len(context_text) > 1500 else context_text}

{debate_summary[:2000] + "...(truncated)" if len(debate_summary) > 2000 else debate_summary}
"""
        full_ceo_response = ""
        for token in ceo_agent.stream_reason(full_ceo_context, query):
            full_ceo_response += token
            yield {
                "event": "token",
                "data": json.dumps({"role": AgentRole.CEO.value, "token": token})
            }
            
        final_decision_parsed, _ = ceo_agent._parse_json(full_ceo_response)
        if not final_decision_parsed:
            final_decision_parsed = full_ceo_response # Fallback to raw text

        # Final Result Event
        final_payload = {
            "query": query,
            "context_used": [r["text"][:100] + "..." for r in context_results],
            "round_1_opinions": round_1_outputs,
            "final_decision": final_decision_parsed
        }
        
        yield {"event": "result", "data": json.dumps(final_payload)}
        yield {"event": "status", "data": "Completed"}

    def run_session(self, query: str, document_ids: List[str] = None, progress_callback=None):
        """
        Legacy synchronous wrapper (blocking).
        Collects all stream events and returns final result.
        """
        import queue
        import threading
        
        result_queue = queue.Queue()
        
        def run_async_in_thread():
            async def _collect():
                final_res = None
                async for event in self.run_session_stream(query, document_ids):
                    if event["event"] == "status" and progress_callback:
                        progress_callback(event["data"])
                    if event["event"] == "result":
                        final_res = json.loads(event["data"])
                result_queue.put(final_res)

            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(_collect())
            loop.close()

        t = threading.Thread(target=run_async_in_thread)
        t.start()
        t.join()
        
        return result_queue.get()
