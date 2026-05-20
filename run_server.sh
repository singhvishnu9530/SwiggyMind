#!/bin/bash
# Run SwiggyMind FastAPI server
export PYTHONPATH=.
source venv/bin/activate
uvicorn src.api.server:app --reload --host 0.0.0.0 --port 8000
