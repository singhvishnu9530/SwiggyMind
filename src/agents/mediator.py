import json
from src.models.state import AgentState
from langchain_core.tools import tool
from deepagents import create_deep_agent

@tool
def resolve_negotiation(conflict_resolved: bool, final_proposal: dict, reasoning: str) -> str:
    """Finalize deal. Args: conflict_resolved, final_proposal, reasoning."""
    return "NEGOTIATION_RESOLVED"

def get_mediator_node():
    return create_deep_agent(
        model="groq:openai/gpt-oss-20b",
        tools=[resolve_negotiation],
        system_prompt="""
        Mediator. Goal: Resolve conflicts.
        Format: <function=name>{"arg": "val"}</function>
        """
    )
