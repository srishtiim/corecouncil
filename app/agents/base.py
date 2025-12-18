from app.core.llm import BaseLLM, get_llm
from app.agents.prompts import AgentRole, SYSTEM_PROMPTS

class BaseAgent:
    def __init__(self, role: AgentRole, name: str = None):
        self.role = role
        self.name = name or role.value
        self.system_prompt = SYSTEM_PROMPTS[role]
        self.llm: BaseLLM = get_llm()

    def reason(self, context: str, query: str) -> dict:
        """
        Generates a reasoning response based on the context and query.
        Returns a dictionary strictly adhering to the JSON schema.
        """
        user_prompt = f"""
Context:
{context}

Question:
{query}

Please provide your analysis as {self.role.value}. Output strictly valid JSON.
"""
        # First attempt
        raw_output = self.llm.generate(self.system_prompt, user_prompt)
        parsed, error = self._parse_json(raw_output)
        
        if parsed:
            return parsed
            
        # Retry logic (Phase A Requirement 3.3)
        print(f"[Agent {self.name}] JSON Validation Failed: {error}. Retrying...")
        retry_prompt = f"""
Error parsing previous output: {error}.
Please correct the JSON format. Do not output any text other than the JSON object.
Original Query: {query}
"""
        retry_output = self.llm.generate(self.system_prompt, retry_prompt)
        parsed, error_retry = self._parse_json(retry_output)
        
        if parsed:
            return parsed
            
        # Fallback / Fail Loudly
        raise ValueError(f"Agent {self.name} failed to produce valid JSON after retry. Error: {error_retry}")

    def _parse_json(self, text: str) -> tuple[dict, str]:
        """
        Attempts to parse JSON from text, handling common LLM formatting issues (markdown blocks).
        Returns (parsed_dict, error_message).
        """
        import json
        import re
        
        try:
            # Strip markdown code blocks if present
            # Match content between ```json and ``` or just ``` and ```
            match = re.search(r"```(?:json)?(.*?)```", text, re.DOTALL)
            if match:
                text = match.group(1)
            
            text = text.strip()
            data = json.loads(text)
            
            # Validate required keys based on role (Phase A Requirement 3.2 & 3.3)
            # Common keys for all non-CEO agents
            required_keys = ["position", "arguments", "evidence", "confidence"]
            
            if self.role == AgentRole.CEO:
                required_keys = ["final_decision", "tradeoffs", "conflicts", "sources"]
                
            missing = [k for k in required_keys if k not in data]
            if missing:
                return None, f"Missing required keys: {missing}"
                
            return data, None
            
        except json.JSONDecodeError as e:
            return None, f"Invalid JSON format: {str(e)}"
        except Exception as e:
            return None, str(e)

    async def a_reason(self, context: str, query: str) -> dict:
        """
        Async version of reason (currently synchronous wrapper, but future-proof).
        """
        return self.reason(context, query)
