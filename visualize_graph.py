"""
Visualize the LangGraph workflow as a Mermaid diagram.
Run: python visualize_graph.py
"""
import os
from dotenv import load_dotenv
load_dotenv()

from src.graph.workflow import build_workflow

app = build_workflow()

# Print Mermaid diagram to terminal
print("\n=== SwiggyMind LangGraph — Mermaid Diagram ===\n")
print(app.get_graph().draw_mermaid())
print("\n=== Copy the above into https://mermaid.live to visualize ===\n")

# Also save as PNG if dependencies available
try:
    png = app.get_graph().draw_mermaid_png()
    with open("graph_visualization.png", "wb") as f:
        f.write(png)
    print("✅ Graph saved as: graph_visualization.png")
except Exception as e:
    print(f"ℹ️  PNG export skipped ({e})")
    print("   Install 'playwright' + 'pip install playwright && playwright install' for PNG export")
