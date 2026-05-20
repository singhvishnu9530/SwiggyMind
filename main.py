import os
import json

# ⚠️ Load .env FIRST before any LangChain imports
from dotenv import load_dotenv
load_dotenv()

from langsmith import Client
from src.graph.workflow import build_workflow
from src.models.state import AgentState

def setup_langsmith():
    api_key = os.environ.get("LANGCHAIN_API_KEY")
    tracing = os.environ.get("LANGCHAIN_TRACING_V2")
    project = os.environ.get("LANGCHAIN_PROJECT", "default")
    if api_key and tracing == "true":
        try:
            Client()
            print(f"✅ LangSmith Tracing Active | Project: '{project}'")
            print(f"   → View: https://smith.langchain.com/projects\n")
        except Exception as e:
            print(f"⚠️  LangSmith connection failed: {e}\n")

def run_negotiation(intent: str, budget: float, user_lat: float, user_lng: float, user_area: str):
    if not os.environ.get("GROQ_API_KEY"):
        print("❌ Please set GROQ_API_KEY in .env")
        return

    app = build_workflow()

    initial_state = AgentState(
        user_intent=intent,
        max_budget=budget,
        user_lat=user_lat,
        user_lng=user_lng,
        user_area=user_area,
    )

    print(f"🚀 Starting Negotiation for: '{intent}' (Budget: ₹{budget})\n")

    for output in app.stream(initial_state, config={"recursion_limit": 15}):
        for key, value in output.items():
            print(f"--- Node: {key} ---")
            if key == "location_filter":
                pass  # Already printed inside the node
            elif "user_proposals" in value and value["user_proposals"]:
                p = value['user_proposals'][-1]
                print(f"  💰 User proposed: ₹{p.total_price} | Discount: ₹{p.discount}")
            elif "restaurant_proposals" in value and value["restaurant_proposals"]:
                p = value['restaurant_proposals'][-1]
                print(f"  🍕 Restaurant proposed: ₹{p.total_price} | Margin Score: {p.margin_score:.1f}")
            elif "delivery_proposals" in value and value["delivery_proposals"]:
                p = value['delivery_proposals'][-1]
                print(f"  🛵 Delivery: ETA {p.estimated_time}m | Fee ₹{p.delivery_fee}")
            elif key == "mediator":
                status = value.get('status')
                print(f"  🤝 Mediator: {status}")
                if status == 'resolved' and 'final_proposal' in value:
                    fp = value['final_proposal']
                    total = fp.total_price - fp.discount + fp.delivery_fee
                    print(f"\n{'='*47}")
                    print(f"  ✅  FINAL RECOMMENDATION")
                    print(f"{'='*47}")
                    print(f"  Restaurant : {fp.restaurant_id}")
                    print(f"  Items      : {[i.name for i in fp.items]}")
                    print(f"  Price      : ₹{fp.total_price}")
                    print(f"  Discount   : -₹{fp.discount}")
                    print(f"  Delivery   : +₹{fp.delivery_fee}")
                    print(f"  ETA        : {fp.estimated_time} mins")
                    print(f"  {'─'*43}")
                    print(f"  TOTAL      : ₹{total:.2f}")
                    print(f"{'='*47}\n")
            print()

if __name__ == "__main__":
    setup_langsmith()

    # ── Auto-detect location (like Swiggy does on first launch) ──
    print("📡 Detecting your location...\n")
    from src.utils.location import get_location_from_ip
    loc = get_location_from_ip()
    print(f"📍 Detected: {loc['display']} ({loc['lat']}, {loc['lng']})\n")

    run_negotiation(
        intent="I want a couple of pizzas and a drink",
        budget=550.0,
        user_lat=loc["lat"],
        user_lng=loc["lng"],
        user_area=loc["display"],
    )
