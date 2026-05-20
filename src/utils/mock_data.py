import math
from typing import Optional

# ─────────────────────────────────────────
# 📍 RESTAURANTS DATABASE (with lat/lng)
# ─────────────────────────────────────────
MOCK_RESTAURANTS = [
    {
        "id": "r1",
        "name": "Pizza Paradise",
        "cuisine": "Italian",
        "rating": 4.3,
        "lat": 12.9512,  # Kundalahalli / Mahadevapura
        "lng": 77.7145,
        "area": "Mahadevapura",
        "base_delivery_time": 15,
        "menu": [
            {"id": "i1", "name": "Margherita Pizza",    "price": 250, "margin_percentage": 0.20, "is_upsell": False},
            {"id": "i2", "name": "Pepperoni Pizza",     "price": 350, "margin_percentage": 0.25, "is_upsell": False},
            {"id": "i3", "name": "Cheese Garlic Bread", "price": 120, "margin_percentage": 0.50, "is_upsell": True},
            {"id": "i4", "name": "Coke 500ml",          "price": 60,  "margin_percentage": 0.60, "is_upsell": True},
        ]
    },
    {
        "id": "r2",
        "name": "Burger Bros",
        "cuisine": "American",
        "rating": 4.1,
        "lat": 12.9560,
        "lng": 77.7200,
        "area": "Whitefield",
        "base_delivery_time": 18,
        "menu": [
            {"id": "i5", "name": "Classic Cheeseburger", "price": 180, "margin_percentage": 0.15, "is_upsell": False},
            {"id": "i6", "name": "Double Patty Burger",  "price": 280, "margin_percentage": 0.20, "is_upsell": False},
            {"id": "i7", "name": "Large Fries",          "price": 120, "margin_percentage": 0.70, "is_upsell": True},
            {"id": "i8", "name": "Thick Shake",          "price": 150, "margin_percentage": 0.55, "is_upsell": True},
        ]
    },
    {
        "id": "r3",
        "name": "Spice Garden",
        "cuisine": "Indian",
        "rating": 4.5,
        "lat": 12.9480,
        "lng": 77.7100,
        "area": "Kundalahalli",
        "base_delivery_time": 20,
        "menu": [
            {"id": "i9",  "name": "Butter Chicken", "price": 320, "margin_percentage": 0.18, "is_upsell": False},
            {"id": "i10", "name": "Dal Makhani",    "price": 220, "margin_percentage": 0.22, "is_upsell": False},
            {"id": "i11", "name": "Garlic Naan x2", "price": 80,  "margin_percentage": 0.65, "is_upsell": True},
            {"id": "i12", "name": "Lassi",          "price": 70,  "margin_percentage": 0.60, "is_upsell": True},
        ]
    },
    {
        "id": "r4",
        "name": "Dragon Wok",
        "cuisine": "Chinese",
        "rating": 3.9,
        "lat": 12.9600,
        "lng": 77.7250,
        "area": "Brookefield",
        "base_delivery_time": 22,
        "menu": [
            {"id": "i13", "name": "Hakka Noodles", "price": 180, "margin_percentage": 0.20, "is_upsell": False},
            {"id": "i14", "name": "Manchurian",    "price": 200, "margin_percentage": 0.25, "is_upsell": False},
            {"id": "i15", "name": "Spring Rolls",  "price": 120, "margin_percentage": 0.55, "is_upsell": True},
        ]
    }
]

# ─────────────────────────────────────────
# 🛵 DELIVERY PARTNERS
# ─────────────────────────────────────────
MOCK_DELIVERY_PARTNERS = [
    {"id": "d1", "name": "Ravi Kumar",   "lat": 12.9340, "lng": 77.6250, "is_available": True},
    {"id": "d2", "name": "Amit Singh",   "lat": 12.9200, "lng": 77.6350, "is_available": True},
    {"id": "d3", "name": "Priya Sharma", "lat": 12.9500, "lng": 77.6100, "is_available": False},
    {"id": "d4", "name": "Suresh Babu",  "lat": 12.9300, "lng": 77.6300, "is_available": True},
]

# ─────────────────────────────────────────
# 📐 DISTANCE UTILITIES
# ─────────────────────────────────────────
def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    R = 6371
    d_lat = math.radians(lat2 - lat1)
    d_lng = math.radians(lng2 - lng1)
    a = math.sin(d_lat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lng/2)**2
    return R * 2 * math.asin(math.sqrt(a))

def km_to_delivery_fee(distance_km: float) -> float:
    return round(15 + (distance_km * 5), 1)

def km_to_transit_mins(distance_km: float) -> int:
    return max(5, int((distance_km / 20) * 60))

# ─────────────────────────────────────────
# 🔍 HELPERS
# ─────────────────────────────────────────
def get_nearby_restaurants(user_lat: float, user_lng: float, radius_km: float = 10.0) -> list:
    """Filter restaurants within radius_km and attach distance/fee/eta info."""
    nearby = []
    for r in MOCK_RESTAURANTS:
        dist = haversine_km(user_lat, user_lng, r["lat"], r["lng"])
        if dist <= radius_km:
            transit = km_to_transit_mins(dist)
            fee = km_to_delivery_fee(dist)
            nearby.append({
                **r,
                "distance_km": round(dist, 2),
                "transit_mins": transit,
                "delivery_fee": fee,
                "total_eta_mins": r["base_delivery_time"] + transit
            })
    return sorted(nearby, key=lambda x: x["distance_km"])

def get_nearest_driver(restaurant_lat: float, restaurant_lng: float) -> Optional[dict]:
    available = [d for d in MOCK_DELIVERY_PARTNERS if d["is_available"]]
    if not available:
        return None
    return min(available, key=lambda d: haversine_km(restaurant_lat, restaurant_lng, d["lat"], d["lng"]))

def get_restaurant_by_id(restaurant_id: str) -> Optional[dict]:
    return next((r for r in MOCK_RESTAURANTS if r["id"] == restaurant_id), None)

# Legacy helpers (kept for backward compatibility with delivery_agent)
USER_LOCATION = "Midtown"

def get_restaurant_data(restaurant_id: str) -> dict:
    return get_restaurant_by_id(restaurant_id) or {}

def get_delivery_info(restaurant_location: str, user_location: str = USER_LOCATION) -> dict:
    return {"added_time": 15, "fee": 30.0}
