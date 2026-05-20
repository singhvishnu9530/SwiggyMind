"""
Location utilities for SwiggyMind.

How Swiggy fetches location in production:
  1. Mobile/Browser sends GPS lat/lng to the backend
  2. Backend does reverse geocoding (lat/lng → human-readable area)
  3. Backend filters restaurants within delivery radius

For our MCP server:
  - lat/lng will come from the MCP client request (user's device GPS)

For local demo/testing (this file):
  - Auto-detect approximate location from IP using ipapi.co (free, no key needed)
  - Falls back to a default (Bengaluru) if detection fails
"""

import requests

# ── Default fallback location (Bengaluru) ──────────────────
DEFAULT_LOCATION = {
    "lat": 12.9352,
    "lng": 77.6245,
    "area": "Koramangala",
    "city": "Bengaluru",
    "display": "Koramangala, Bengaluru"
}

def get_location_from_ip() -> dict:
    """
    Auto-detect user location from their IP address.
    Uses ipapi.co — FREE, no API key required.
    Returns lat, lng, area, city as a dict.
    """
    try:
        response = requests.get("https://ipapi.co/json/", timeout=5)
        data = response.json()

        lat  = data.get("latitude")
        lng  = data.get("longitude")
        city = data.get("city", "Unknown City")
        region = data.get("region", "")

        if not lat or not lng:
            raise ValueError("No coordinates in response")

        return {
            "lat": float(lat),
            "lng": float(lng),
            "area": city,
            "city": region,
            "display": f"{city}, {region}"
        }

    except Exception as e:
        print(f"  ⚠️  IP location failed ({e}). Using default: {DEFAULT_LOCATION['display']}")
        return DEFAULT_LOCATION


def get_location_from_coords(lat: float, lng: float) -> dict:
    """
    Given lat/lng (from device GPS), do reverse geocoding
    to get a human-readable area name.
    Uses Nominatim (OpenStreetMap) — FREE, no API key required.
    """
    try:
        headers = {"User-Agent": "SwiggyMind/1.0 (builders@swiggy.in)"}
        url = f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lng}&format=json"
        response = requests.get(url, headers=headers, timeout=5)
        data = response.json()

        address = data.get("address", {})
        area = (
            address.get("suburb") or
            address.get("neighbourhood") or
            address.get("city_district") or
            address.get("county") or
            "Unknown Area"
        )
        city = address.get("city") or address.get("state_district") or address.get("state", "")

        return {
            "lat": lat,
            "lng": lng,
            "area": area,
            "city": city,
            "display": f"{area}, {city}"
        }

    except Exception as e:
        print(f"  ⚠️  Reverse geocoding failed ({e}). Using coordinates only.")
        return {
            "lat": lat, "lng": lng,
            "area": f"({lat},{lng})", "city": "",
            "display": f"Lat: {lat}, Lng: {lng}"
        }
