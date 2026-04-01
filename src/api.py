"""
FastAPI backend for Smart Money Coach.
Serves the coaching API and demo UI.
"""

import os
import sys
import json
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Add src to path
sys.path.insert(0, os.path.dirname(__file__))

from agents import run_coach
from mock_data import KID_PROFILES, generate_transactions, get_spending_summary, detect_patterns

app = FastAPI(
    title="Smart Money Coach",
    description="AI-powered financial coaching agent for kids and families",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- API Endpoints ---

@app.get("/api/profiles")
async def get_profiles():
    """Get all kid profiles."""
    return {"profiles": KID_PROFILES}


@app.get("/api/coach/{kid_id}")
async def get_coaching(kid_id: str):
    """Run the full coaching pipeline for a kid."""
    result = run_coach(kid_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])

    return {
        "kid_id": kid_id,
        "profile": result["profile"],
        "analysis": result.get("analysis"),
        "nudges": result.get("nudges"),
        "parent_summary": result.get("parent_summary"),
        "errors": result.get("errors", [])
    }


@app.get("/api/transactions/{kid_id}")
async def get_transactions(kid_id: str, days: int = 30):
    """Get mock transactions for a kid."""
    profile = next((k for k in KID_PROFILES if k["id"] == kid_id), None)
    if not profile:
        raise HTTPException(status_code=404, detail=f"Profile '{kid_id}' not found")

    transactions = generate_transactions(profile, days=days)
    summary = get_spending_summary(transactions)

    return {
        "kid_id": kid_id,
        "transactions": transactions[:50],  # Limit for demo
        "summary": summary,
        "total_count": len(transactions)
    }


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "smart-money-coach"}


# --- Demo UI ---

@app.get("/", response_class=HTMLResponse)
async def demo_ui():
    """Serve the demo UI."""
    html_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "demo.html")
    if os.path.exists(html_path):
        with open(html_path, "r") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="<h1>Demo UI not found. Run from project root.</h1>")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
