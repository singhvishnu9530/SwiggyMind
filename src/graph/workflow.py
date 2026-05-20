from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
import json

from src.models.state import AgentState, Item, Proposal
from src.agents.user_agent import get_user_agent_node
from src.agents.restaurant_agent import get_restaurant_agent_node
from src.agents.delivery_agent import get_delivery_agent_node
from src.agents.mediator import get_mediator_node

from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage, HumanMessage, RemoveMessage

# ── Universal Sync Logic ─────────────────────────────────────
def summarize_history(state: AgentState):
    """Summarizes the history if it gets too long and clears messages."""
    if len(state.messages) < 10:
        return {}
        
    llm = init_chat_model("groq:llama-3.1-8b-instant")
    
    # Create the summarization prompt
    summary_content = state.summary if state.summary else "No previous summary."
    prompt = f"""
    Current Summary: {summary_content}
    
    New messages have been added. Update the summary to include the key points of the 
    ongoing negotiation, including found restaurants, items selected, and current prices.
    Be extremely concise (max 3 sentences).
    """
    
    # We pass the full history to the summarizer
    response = llm.invoke(state.messages + [HumanMessage(content=prompt)])
    
    # Delete old messages except the last 2 to keep context
    delete_messages = [RemoveMessage(id=m.id) for m in state.messages[:-2] if hasattr(m, "id")]
    
    return {
        "summary": response.content,
        "messages": delete_messages
    }

def sync_logic(state: AgentState):
    """Internal helper to extract tool calls from any agent."""
    updates = {}
    existing_ids = {r["id"] for r in state.nearby_restaurants}
    new_restaurants = list(state.nearby_restaurants)
    
    for msg in reversed(state.messages):
        # Sync Search
        if msg.type == "tool" and msg.name == "search_local_database":
            try:
                results = json.loads(msg.content)
                for r in results:
                    if r["id"] not in existing_ids:
                        new_restaurants.append(r)
                        existing_ids.add(r["id"])
            except: pass
            
        if hasattr(msg, "tool_calls"):
            for tc in msg.tool_calls:
                if tc["name"] == "submit_user_order":
                    args = tc["args"]
                    items = [Item(**it) for it in args.get('items', [])]
                    updates["user_proposals"] = state.user_proposals + [Proposal(
                        restaurant_id=str(args.get('restaurant_id')),
                        items=items,
                        total_price=sum(it.price for it in items),
                        discount=float(args.get('discount_requested', 0.0))
                    )]
                elif tc["name"] == "submit_restaurant_proposal":
                    args = tc["args"]
                    items = [Item(**it) for it in args.get('items', [])]
                    total_p = sum(it.price for it in items)
                    
                    # Safe check for previous user proposal
                    u_proposal = state.user_proposals[-1] if state.user_proposals else None
                    rest_id = str(args.get('restaurant_id')) if args.get('restaurant_id') else (u_proposal.restaurant_id if u_proposal else "unknown")
                    
                    updates["restaurant_proposals"] = state.restaurant_proposals + [Proposal(
                        restaurant_id=rest_id,
                        items=items,
                        total_price=total_p,
                        discount=float(args.get('discount_granted', 0.0)),
                        margin_score=sum(it.margin_percentage for it in items) * total_p
                    )]
                elif tc["name"] == "submit_delivery_logistics":
                    args = tc["args"]
                    # Safe check for previous restaurant proposal
                    last_rest = state.restaurant_proposals[-1] if state.restaurant_proposals else None
                    if last_rest:
                        updates["delivery_proposals"] = state.delivery_proposals + [Proposal(
                            **last_rest.model_dump(),
                            estimated_time=int(args.get('estimated_time', 30)),
                            delivery_fee=float(args.get('delivery_fee', 40.0)),
                            distance_score=float(args.get('distance_score', 0.5))
                        )]
                elif tc["name"] == "resolve_negotiation":
                    args = tc["args"]
                    if args.get("conflict_resolved"):
                        updates["final_proposal"] = Proposal(**args.get("final_proposal"))
                        updates["status"] = "resolved"
                    else:
                        updates["status"] = "in_progress"
                        updates["iteration_count"] = state.iteration_count + 1

    if new_restaurants != state.nearby_restaurants:
        updates["nearby_restaurants"] = new_restaurants
        
    # 2. Inject Summary into history if it exists
    if state.summary:
        updates["messages"] = [SystemMessage(content=f"PREVIOUS CONVERSATION SUMMARY: {state.summary}")] + updates.get("messages", [])
        
    return updates

# ── Specialized Sync Nodes ───────────────────────────────────
def user_sync(state: AgentState): return sync_logic(state)
def rest_sync(state: AgentState): return sync_logic(state)
def deliv_sync(state: AgentState): return sync_logic(state)
def med_sync(state: AgentState): return sync_logic(state)

# ── Routing ──────────────────────────────────────────────────
def route_after_user(state: AgentState):
    if state.user_proposals: return "restaurant_agent"
    return "user_agent"

def route_after_rest(state: AgentState):
    if state.restaurant_proposals: return "delivery_agent"
    return "restaurant_agent"

def route_after_deliv(state: AgentState):
    if state.delivery_proposals: return "mediator"
    return "delivery_agent"

def route_after_med(state: AgentState):
    if state.status == "resolved" or state.iteration_count >= 5:
        return END
    return "user_agent"

# ── Build ────────────────────────────────────────────────────
def build_workflow():
    workflow = StateGraph(AgentState)

    workflow.add_node("user_agent",        get_user_agent_node())
    workflow.add_node("user_sync",         user_sync)
    workflow.add_node("restaurant_agent",  get_restaurant_agent_node())
    workflow.add_node("rest_sync",         rest_sync)
    workflow.add_node("delivery_agent",    get_delivery_agent_node())
    workflow.add_node("deliv_sync",        deliv_sync)
    workflow.add_node("mediator",          get_mediator_node())
    workflow.add_node("med_sync",          med_sync)
    workflow.add_node("summarizer",        summarize_history)

    workflow.set_entry_point("user_agent")
    
    workflow.add_edge("user_agent",       "user_sync")
    workflow.add_conditional_edges("user_sync", route_after_user, {
        "restaurant_agent": "restaurant_agent",
        "user_agent": "user_agent"
    })
    
    workflow.add_edge("restaurant_agent", "rest_sync")
    workflow.add_conditional_edges("rest_sync", route_after_rest, {
        "delivery_agent": "delivery_agent",
        "restaurant_agent": "restaurant_agent"
    })
    
    workflow.add_edge("delivery_agent",   "deliv_sync")
    workflow.add_conditional_edges("deliv_sync", route_after_deliv, {
        "mediator": "mediator",
        "delivery_agent": "delivery_agent"
    })
    
    workflow.add_edge("mediator",         "med_sync")
    workflow.add_edge("med_sync",         "summarizer")
    workflow.add_conditional_edges("summarizer", route_after_med, {
        END: END, 
        "user_agent": "user_agent"
    })

    return workflow.compile()
