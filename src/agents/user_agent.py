import json
from typing import List
from src.tools.local_search_tool import search_local_database
from langchain_core.tools import tool
from deepagents import create_deep_agent

def get_user_agent_node():
    # Compacting prompt to stay under 8k TPM limit.
    return create_deep_agent(
        model="groq:openai/gpt-oss-20b",
        tools=[search_local_database, submit_user_order],
        system_prompt="""
        User Agent. Goal: Search & Order.
        Tool format: <function=name>{"arg": "val"}</function>
        Example: <function=search_local_database>{"query": "pizza"}</function>
        """
    )

@tool
def submit_user_order(restaurant_id: str, items: List[dict], discount_requested: float = 0.0) -> str:
    """
    Finalize order.
    Args:
        restaurant_id: Restaurant ID.
        items: List of items with id, name, price, margin_percentage.
        discount_requested: Discount ₹.
    """
    return "ORDER_SUBMITTED"
