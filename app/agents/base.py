from app.core.llm import BaseLLM, get_llm
from app.agents.prompts import AgentRole, SYSTEM_PROMPTS

class BaseAgent:
    def __init__(self, role: AgentRole, name: str = None):
        self.role = role
        self.name = name or role.value
        self.system_prompt = SYSTEM_PROMPTS[role]
        self.llm: BaseLLM = get_llm()

    def stream_reason(self, context: str, query: str):
        """
        Yields tokens for streaming response.
        Relaxed JSON validation (best effort) since we stream raw text.
        """
        user_prompt = f"""
Context:
{context}

Question:
{query}

Please provide your analysis as {self.role.value}. Output strictly valid JSON.
"""
        # Stream raw tokens
        # We will accumulate full text in the service layer to validate JSON at the end if needed,
        # but for the UI stream, we just yield what we get.
        for token in self.llm.stream(self.system_prompt, user_prompt, temperature=0.2):
            yield token

    def _parse_json(self, text: str) -> tuple[dict, str]:
        """
        Attempts to parse JSON from text, handling common LLM formatting issues (markdown blocks).
        Returns (parsed_dict, error_message).
        """
        import json
        import re
        
        try:
            # SIMPLIFIED LOGIC: Find first '{' and let standard library parse one object.
            # json.JSONDecoder().raw_decode(text) parses the first valid object and ignores trailing text.
            start_index = text.find('{')
            if start_index == -1:
                raise ValueError("No JSON object found")
                
            json_text = text[start_index:]
            data, _ = json.JSONDecoder().raw_decode(json_text)
            
            # Validate required keys
            required_keys = ["position", "arguments", "evidence", "confidence"]
            if self.role == AgentRole.CEO:
                required_keys = ["final_decision", "tradeoffs", "conflicts", "sources"]
                
            missing = [k for k in required_keys if k not in data]
            if missing:
                return None, f"Missing required keys: {missing}"
                
            return data, None

        except Exception as e:
            # Fallback: Salvage content
            # If everything fails, wrap the raw text in a mock JSON so the user sees something.
            print(f"JSON Parse Failed: {str(e)}. Salvaging raw text.")
            
            clean_text = text.replace('"', "'").replace("\n", " ").strip()
            # Truncate if insanely long to fit in UI
            if len(clean_text) > 800:
                clean_text = clean_text[:800] + "..."
                
            fallback_data = {
                "position": "Analysis (Format Warning)",
                "arguments": [f"Raw Output: {clean_text}"],
                "evidence": ["Model output could not be parsed strictly"],
                "confidence": 0.5
            }
            
            if self.role == AgentRole.CEO:
                 fallback_data = {
                    "final_decision": "Analysis (Format Warning)",
                    "tradeoffs": [f"Raw Output: {clean_text}"],
                    "conflicts": [],
                    "sources": ["Model output could not be parsed strictly"]
                }
            
            return fallback_data, None

    async def a_reason(self, context: str, query: str) -> dict:
        """
        Async version of reason (currently synchronous wrapper, but future-proof).
        """

