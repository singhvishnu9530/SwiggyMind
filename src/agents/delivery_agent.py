import json
from typing import List
from src.models.state import AgentState
from langchain_core.tools import tool
from deepagents import create_deep_agent

@tool
def submit_delivery_logistics(estimated_time: int, delivery_fee: float, distance_score: float) -> str:
    """Set delivery info. Args: estimated_time, delivery_fee, distance_score."""
    return "DELIVERY_LOGISTICS_SUBMITTED"

def get_delivery_agent_node():
    return create_deep_agent(
        model="groq:openai/gpt-oss-20b",
        tools=[submit_delivery_logistics],
        system_prompt="""
        Delivery Agent. Goal: ETA/Fees.
        Format: <function=name>{"arg": "val"}</function>
        """
    )
