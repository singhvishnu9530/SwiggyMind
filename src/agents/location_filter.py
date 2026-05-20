from src.models.state import AgentState
from src.utils.mock_data import get_nearby_restaurants

def location_filter_node(state: AgentState) -> dict:
    """
    Step 1 of the pipeline.
    Takes the user's lat/lng, finds all restaurants within 5km,
    sorts them by distance, and loads them into the state.
    """
    print(f"\n  📍 User Location : {state.user_area} ({state.user_lat}, {state.user_lng})")

    nearby = get_nearby_restaurants(state.user_lat, state.user_lng, radius_km=5.0)

    if not nearby:
        print("  ❌ No restaurants found within 5km!")
        return {"nearby_restaurants": [], "status": "failed"}

    print(f"  🏪 Found {len(nearby)} restaurants nearby:\n")
    for r in nearby:
        print(f"     • {r['name']} ({r['area']}) — {r['distance_km']} km | ETA ~{r['total_eta_mins']} mins | Fee ₹{r['delivery_fee']}")

    return {"nearby_restaurants": nearby}
