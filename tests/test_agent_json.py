import pytest
from unittest.mock import MagicMock
from app.agents.base import BaseAgent
from app.agents.prompts import AgentRole

class MockLLM:
    def __init__(self):
        self.call_count = 0
        self.responses = []
    
    def generate(self, system_prompt, user_prompt, temperature=0.2):
        response = self.responses[self.call_count]
        self.call_count += 1
        return response

def test_agent_valid_json():
    agent = BaseAgent(AgentRole.MARKETING)
    agent.llm = MockLLM()
    # Mock return valid JSON
    agent.llm.responses = [
        '{"position": "Buy", "arguments": ["Good value"], "evidence": ["Page 1"], "confidence": 0.9}'
    ]
    
    result = agent.reason("ctx", "query")
    assert result["position"] == "Buy"
    assert result["confidence"] == 0.9

def test_agent_retry_logic():
    agent = BaseAgent(AgentRole.MARKETING)
    agent.llm = MockLLM()
    # First response: Invalid (Markdown or garbage)
    # Second response: Valid JSON
    agent.llm.responses = [
        "Sure, here is the JSON:\n```json\ninvalid_key: value\n```", 
        '{"position": "Retry Success", "arguments": ["Fixed"], "evidence": ["Page 2"], "confidence": 1.0}'
    ]
    
    result = agent.reason("ctx", "query")
    assert agent.llm.call_count == 2
    assert result["position"] == "Retry Success"

def test_agent_fail_loudly():
    agent = BaseAgent(AgentRole.MARKETING)
    agent.llm = MockLLM()
    # Both fail
    agent.llm.responses = ["garbage", "garbage"]
    
    with pytest.raises(ValueError) as excinfo:
        agent.reason("ctx", "query")
    assert "failed to produce valid JSON" in str(excinfo.value)
