from app.agents.base import BaseAgent
from app.agents.prompts import AgentRole

class AgentFactory:
    @staticmethod
    def create_agent(role: str) -> BaseAgent:
        try:
            agent_role = AgentRole(role)
            return BaseAgent(agent_role)
        except ValueError:
            raise ValueError(f"Unknown agent role: {role}")

    @staticmethod
    def create_council() -> list[BaseAgent]:
        """Creates a standard council with all department heads and CEO."""
        return [
            BaseAgent(AgentRole.MARKETING),
            BaseAgent(AgentRole.FINANCE),
            BaseAgent(AgentRole.PRODUCT),
            BaseAgent(AgentRole.LEGAL),
            BaseAgent(AgentRole.CEO)
        ]
