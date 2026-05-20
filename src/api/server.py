"""
SwiggyMind FastAPI Server
"""
import os
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from src.graph.workflow import build_workflow
from src.models.state import AgentState
from src.utils.location import get_location_from_coords

app = FastAPI(title="SwiggyMind API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="frontend"), name="static")

class OrderRequest(BaseModel):
    intent: str
    budget: float
    lat: float
    lng: float

@app.get("/")
async def root():
    return FileResponse("frontend/index.html")

@app.post("/api/negotiate")
async def negotiate(request: OrderRequest):
    # Reverse geocode lat/lng → area name (free, no API key)
    loc = get_location_from_coords(request.lat, request.lng)

    app_graph = build_workflow()
    initial_state = AgentState(
        user_intent=request.intent,
        max_budget=request.budget,
        user_lat=request.lat,
        user_lng=request.lng,
        user_area=loc["display"],
    )

    final_state = app_graph.invoke(initial_state, config={"recursion_limit": 100})

    nearby = final_state.get("nearby_restaurants", [])
    final_proposal = final_state.get("final_proposal")
    status = final_state.get("status", "failed")

    fp = None
    if final_proposal and hasattr(final_proposal, "model_dump"):
        fp = final_proposal.model_dump()
        fp["items"] = [
            i if isinstance(i, dict) else i.model_dump()
            for i in final_proposal.items
        ]
        fp["total_cost"] = round(
            final_proposal.total_price - final_proposal.discount + final_proposal.delivery_fee, 2
        )

    return {
        "status": status,
        "location_detected": loc["display"],
        "nearby_restaurants": [
            {
                "name": r["name"],
                "area": r["area"],
                "cuisine": r.get("cuisine", ""),
                "rating": r.get("rating", 0),
                "distance_km": r["distance_km"],
                "total_eta_mins": r["total_eta_mins"],
                "delivery_fee": r["delivery_fee"],
            }
            for r in nearby
        ],
        "final_recommendation": fp,
        "message": "Agreement reached!" if status == "resolved" else "No match found within budget.",
    }
