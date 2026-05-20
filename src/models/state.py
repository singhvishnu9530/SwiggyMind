from typing import List, Optional, Sequence
from pydantic import BaseModel, Field
from typing_extensions import Annotated
import operator
from langchain_core.messages import BaseMessage

class Item(BaseModel):
    id: str
    name: str
    price: float
    margin_percentage: float
    is_upsell: bool = False

class Proposal(BaseModel):
    """Represents a proposed order configuration during negotiation."""
    restaurant_id: str
    items: List[Item]
    total_price: float
    discount: float = 0.0
    estimated_time: int = 0
    delivery_fee: float = 0.0
    margin_score: float = 0.0
    distance_score: float = 0.0
    user_value_score: float = 0.0

    def calculate_total_cost(self) -> float:
        return self.total_price - self.discount + self.delivery_fee

class AgentState(BaseModel):
    """The central state object passed around the LangGraph nodes."""

    # ── User Input ──────────────────────────────────────────
    user_intent: str
    max_budget: float

    # ── Location ────────────────────────────────────────────
    user_lat: float = 0.0
    user_lng: float = 0.0
    user_area: str = ""
    nearby_restaurants: List[dict] = Field(default_factory=list)
    assigned_driver: Optional[dict] = None

    # ── Chat history ────────────────────────────────────────
    messages: Annotated[Sequence[BaseMessage], operator.add] = Field(default_factory=list)

    # ── Agent proposals ─────────────────────────────────────
    user_proposals: List[Proposal] = Field(default_factory=list)
    restaurant_proposals: List[Proposal] = Field(default_factory=list)
    delivery_proposals: List[Proposal] = Field(default_factory=list)

    # ── Control ─────────────────────────────────────────────
    iteration_count: int = 0
    final_proposal: Optional[Proposal] = None
    status: str = "in_progress"
    summary: str = ""
