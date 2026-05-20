import json
from typing import List
from src.models.state import AgentState, Item
from langchain_core.tools import tool
from deepagents import create_deep_agent

@tool
def submit_restaurant_proposal(items: List[dict], discount_granted: float = 0.0) -> str:
    """Counter-offer. Args: items (id, name, price, margin_percentage), discount_granted (₹)."""
    return "RESTAURANT_PROPOSAL_SUBMITTED"

def get_restaurant_agent_node():
    return create_deep_agent(
        model="groq:openai/gpt-oss-20b",
        tools=[submit_restaurant_proposal],
        system_prompt="""
        Restaurant Agent. Goal: Maximize margin with upsells.
        Format: <function=name>{"arg": "val"}</function>
        """
    )
