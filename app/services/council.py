from typing import List, Dict
from app.agents.factory import AgentFactory
from app.agents.prompts import AgentRole
from app.services.vector_store import VectorStoreService

class CouncilService:
    def __init__(self):
        self.vector_store = VectorStoreService()
        self.agents = AgentFactory.create_council()

    def run_session(self, query: str, document_ids: List[str] = None, progress_callback=None):
        """
        Runs a full council session:
        1. Context Retrieval
        2. Independent Reasoning
        3. Debate/Review
        4. CEO Synthesis
        """
        # 1. Retrieve Context
        if progress_callback: progress_callback("Retrieving context...")
        # TODO: Filter by document_ids if provided (currently vector store searches all)
        context_results = self.vector_store.search_with_content(query, k=6) # Increased k per PRD
        context_text = "\n\n".join([r["text"] for r in context_results])
        
        # 2. Round 1: Independent Reasoning
        round_1_outputs = {}
        for agent in self.agents:
            if agent.role != AgentRole.CEO: # CEO waits for others
                if progress_callback: progress_callback(f"{agent.role.value} thinking...")
                response = agent.reason(context_text, query)
                round_1_outputs[agent.role.value] = response

        # 3. Round 2: Review (Simplified: Aggregated view)
        # In a real debate, agents would critique specific other agents.
        # Here, we will just pass the summary of Round 1 to the CEO for now, 
        # or have agents refine their views (simulated).
        # For V1, we'll skip a full second LLM pass for non-CEO agents to save time/tokens 
        # and treat the CEO synthesis as the "Result" of the debate.
        
        # 4. Round 3: CEO Synthesis
        if progress_callback: progress_callback("CEO synthesizing final decision...")
        ceo_agent = next(a for a in self.agents if a.role == AgentRole.CEO)
        
        # Construct the "debate context" for the CEO
        debate_summary = "Council Opinions:\n"
        for role, opinion in round_1_outputs.items():
            debate_summary += f"--- {role} ---\n{opinion}\n\n"
            
        full_ceo_context = f"""
Original Context:
{context_text}

{debate_summary}
"""
        final_decision = ceo_agent.reason(full_ceo_context, query)
        
        # Log Metrics
        if progress_callback: progress_callback("Calculating metrics...")
        from app.services.evaluation import EvaluationService
        EvaluationService.log_session_metrics(query, round_1_outputs)

        return {
            "query": query,
            "context_used": [r["text"][:100] + "..." for r in context_results],
            "round_1_opinions": round_1_outputs,
            "final_decision": final_decision
        }
