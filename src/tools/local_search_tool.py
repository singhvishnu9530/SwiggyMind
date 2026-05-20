import json
import os
from langchain_core.tools import tool
from geopy.distance import geodesic

@tool
def search_local_database(latitude: float, longitude: float, query: str) -> list[dict]:
    """
    Search the local Swiggy database for restaurants matching the food query.
    Use this tool when the user asks to find food or restaurants nearby.
    Args:
        latitude: User's latitude (from state)
        longitude: User's longitude (from state)
        query: The main food keyword to search for (e.g., "pizza", "biryani", "burger")
    """
    print(f"\n  🤖 [Tool] Agent autonomously searching local database for: '{query}'...")
    
    file_path = "swiggy_database.json"
    if not os.path.exists(file_path):
        print("  ❌ swiggy_database.json not found!")
        return []
        
    with open(file_path, "r") as f:
        all_restaurants = json.load(f)
        
    results = []
    my_coords = (latitude, longitude)
    query_lower = query.lower()
    # Clean the query and split into keywords
    stop_words = {"and", "with", "the", "a", "an", "i", "want", "some", "of"}
    keywords = [w.strip() for w in query_lower.split() if w.strip() not in stop_words]
    
    for item in all_restaurants:
        cuisines = [c.lower() for c in item.get("cuisine", [])]
        name = item.get("name", "").lower()
        menu_items = [dish["name"].lower() for dish in item.get("menu", [])]
        
        # A restaurant matches if ANY of the user's keywords match its name, cuisine, or menu
        matches = False
        
        # Expand keywords to include categories
        expanded_keywords = list(keywords)
        if any(w in keywords for w in ["drink", "drinks", "beverage", "beverages", "cold"]):
            expanded_keywords.extend(["coke", "pepsi", "sprite", "lassi", "juice", "shake", "soda", "water", "tea", "coffee", "thums", "limca", "thumsup"])
            
        for kw in expanded_keywords:
            if kw in name or any(kw in c for c in cuisines) or any(kw in dish for dish in menu_items):
                matches = True
                break
        
        # If the user's intent is very generic
        if not query or any(w in query_lower for w in ["food", "hungry", "eat", "restaurant", "anything"]):
            matches = True
            
        if matches:
            # Calculate actual distance
            rest_coords = (item.get("latitude"), item.get("longitude"))
            dist = round(geodesic(my_coords, rest_coords).km, 2)
            
            # If distance is too far (e.g., > 20km), you might want to filter, but let's just sort for now
            results.append({
                "id": str(item.get("restaurant_id")),
                "name": item.get("name"),
                "area": item.get("area_name", "Unknown"),
                "cuisine": ", ".join(item.get("cuisine", [])[:2]),
                "rating": item.get("rating", 4.0),
                "distance_km": dist,
                "delivery_fee": round(15 + (dist * 5), 1),
                "total_eta_mins": 20 + int(dist * 3),
                "menu": item.get("menu", [])
            })
            
    # Sort by closest distance and return top 5
    results.sort(key=lambda x: x["distance_km"])
    top_results = results[:5]
    print(f"  🤖 [Tool] Found {len(top_results)} restaurants matching '{query}'. Passing back to Agent...")
    return top_results
