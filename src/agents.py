"""
LangGraph Multi-Agent Orchestration for Smart Money Coach.

Orchestrates three agents:
1. Spending Analyzer → Categorize and detect patterns
2. Nudge Generator → Create age-appropriate coaching messages
3. Parent Summarizer → Generate weekly parent digest

Uses LangGraph's StateGraph for conditional routing and state management.
"""

from typing import Dict, List, Optional, TypedDict, Annotated
from enum import Enum
import json

# LangGraph imports (graceful fallback for demo without langgraph installed)
try:
    from langgraph.graph import StateGraph, END
    LANGGRAPH_AVAILABLE = True
except ImportError:
    LANGGRAPH_AVAILABLE = False

from spending_analyzer import SpendingAnalyzer
from nudge_generator import NudgeGenerator
from parent_summarizer import ParentSummarizer
from mock_data import KID_PROFILES, generate_transactions


# --- State Definition ---

class CoachState(TypedDict):
    """State that flows through the agent graph."""
    kid_id: str
    profile: Dict
    transactions: List[Dict]
    analysis: Optional[Dict]
    nudges: Optional[List[Dict]]
    parent_summary: Optional[Dict]
    errors: List[str]
    stage: str


# --- Agent Nodes ---

def analyze_spending(state: CoachState) -> CoachState:
    """Node 1: Run spending analysis."""
    try:
        analyzer = SpendingAnalyzer()
        analysis = analyzer.analyze(state["transactions"], state["profile"])
        state["analysis"] = analysis
        state["stage"] = "analyzed"
    except Exception as e:
        state["errors"].append(f"SpendingAnalyzer error: {str(e)}")
        state["stage"] = "error"
    return state


def generate_nudges(state: CoachState) -> CoachState:
    """Node 2: Generate coaching nudges based on analysis."""
    try:
        generator = NudgeGenerator()
        nudges = generator.generate_nudges(state["analysis"], state["profile"])
        state["nudges"] = nudges
        state["stage"] = "nudges_generated"
    except Exception as e:
        state["errors"].append(f"NudgeGenerator error: {str(e)}")
        state["stage"] = "error"
    return state


def summarize_for_parent(state: CoachState) -> CoachState:
    """Node 3: Generate parent summary."""
    try:
        summarizer = ParentSummarizer()
        summary = summarizer.generate_summary(
            state["analysis"],
            state["profile"],
            state["nudges"] or []
        )
        state["parent_summary"] = summary
        state["stage"] = "complete"
    except Exception as e:
        state["errors"].append(f"ParentSummarizer error: {str(e)}")
        state["stage"] = "error"
    return state


# --- Routing Logic ---

def should_generate_nudges(state: CoachState) -> str:
    """Decide whether to generate nudges or skip to summary."""
    if state.get("stage") == "error":
        return "end"
    analysis = state.get("analysis", {})
    insights = analysis.get("insights", [])
    # Only generate nudges if there are actionable insights
    if insights:
        return "generate_nudges"
    return "summarize"


def should_summarize(state: CoachState) -> str:
    """Decide whether to generate parent summary."""
    if state.get("stage") == "error":
        return "end"
    return "summarize"


# --- Graph Builder ---

def build_coach_graph():
    """Build the LangGraph agent orchestration graph."""
    if not LANGGRAPH_AVAILABLE:
        return None

    graph = StateGraph(CoachState)

    # Add nodes
    graph.add_node("analyze_spending", analyze_spending)
    graph.add_node("generate_nudges", generate_nudges)
    graph.add_node("summarize_for_parent", summarize_for_parent)

    # Set entry point
    graph.set_entry_point("analyze_spending")

    # Add conditional edges
    graph.add_conditional_edges(
        "analyze_spending",
        should_generate_nudges,
        {
            "generate_nudges": "generate_nudges",
            "summarize": "summarize_for_parent",
            "end": END
        }
    )

    graph.add_conditional_edges(
        "generate_nudges",
        should_summarize,
        {
            "summarize": "summarize_for_parent",
            "end": END
        }
    )

    graph.add_edge("summarize_for_parent", END)

    return graph.compile()


# --- Fallback Pipeline (no LangGraph) ---

def run_pipeline_simple(kid_id: str, transactions: List[Dict], profile: Dict) -> Dict:
    """
    Run the coaching pipeline without LangGraph.
    Sequential execution: analyze → nudge → summarize.
    """
    state = {
        "kid_id": kid_id,
        "profile": profile,
        "transactions": transactions,
        "analysis": None,
        "nudges": None,
        "parent_summary": None,
        "errors": [],
        "stage": "start"
    }

    # Step 1: Analyze
    state = analyze_spending(state)
    if state["stage"] == "error":
        return state

    # Step 2: Generate nudges
    state = generate_nudges(state)

    # Step 3: Parent summary
    state = summarize_for_parent(state)

    return state


# --- Main Entry Point ---

def run_coach(kid_id: str = "kid_001") -> Dict:
    """
    Run the Smart Money Coach for a kid.

    Args:
        kid_id: ID of the kid profile to analyze

    Returns:
        Complete coaching result with analysis, nudges, and parent summary
    """
    # Get kid profile
    profile = next((k for k in KID_PROFILES if k["id"] == kid_id), None)
    if not profile:
        return {"error": f"Kid profile '{kid_id}' not found"}

    # Generate transactions
    transactions = generate_transactions(profile, days=30)

    # Try LangGraph first, fall back to simple pipeline
    if LANGGRAPH_AVAILABLE:
        graph = build_coach_graph()
        initial_state = {
            "kid_id": kid_id,
            "profile": profile,
            "transactions": transactions,
            "analysis": None,
            "nudges": None,
            "parent_summary": None,
            "errors": [],
            "stage": "start"
        }
        result = graph.invoke(initial_state)
    else:
        result = run_pipeline_simple(kid_id, transactions, profile)

    return result


if __name__ == "__main__":
    print("🟢 Running Smart Money Coach")
    print(f"   LangGraph available: {LANGGRAPH_AVAILABLE}")
    print()

    for kid in KID_PROFILES:
        result = run_coach(kid["id"])

        print(f"\n{'='*60}")
        print(f"👤 {result['profile']['name']} (age {result['profile']['age']})")
        print(f"{'='*60}")

        if result.get("analysis"):
            a = result["analysis"]
            print(f"\n📊 Spending: ${a['total_spent']} across {a['total_transactions']} transactions")
            print(f"   Velocity: {a['velocity']['trend']} ({a['velocity']['week_over_week_change']:+.0f}%)")

        if result.get("nudges"):
            print(f"\n💬 Nudges ({len(result['nudges'])}):")
            for nudge in result["nudges"]:
                print(f"   • {nudge['message'][:80]}...")

        if result.get("parent_summary"):
            ps = result["parent_summary"]
            print(f"\n📋 Parent Summary:")
            print(f"   {ps['headline']}")
            print(f"   Health: {ps['overall_health']['emoji']} {ps['overall_health']['score']}/100")

        if result.get("errors"):
            print(f"\n⚠️ Errors: {result['errors']}")
