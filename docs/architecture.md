# Technical Architecture — Smart Money Coach

## System Overview

The Smart Money Coach is a multi-agent AI system that provides personalized financial coaching for kids and weekly digest reports for parents. It runs as three coordinated agents orchestrated by LangGraph.

## Agent Architecture

```
                    ┌─────────────────┐
                    │   API Request   │
                    │  (kid_id, auth) │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │   LangGraph     │
                    │  StateGraph     │
                    │  Orchestrator   │
                    └────────┬────────┘
                             │
              ┌──────────────┼──────────────┐
              │              │              │
     ┌────────▼───────┐ ┌───▼──────┐ ┌────▼──────────┐
     │   Spending     │ │  Nudge   │ │   Parent      │
     │   Analyzer     │ │Generator │ │  Summarizer   │
     │                │ │          │ │               │
     │ • Categorize   │ │ • Age    │ │ • Weekly      │
     │ • Detect       │ │   adapt  │ │   digest      │
     │   patterns     │ │ • RAG    │ │ • Convo       │
     │ • Budget       │ │   lookup │ │   starters    │
     │   check        │ │ • Tone   │ │ • Health      │
     │ • Velocity     │ │   match  │ │   score       │
     └────────────────┘ └──────────┘ └───────────────┘
              │              │              │
              │         ┌────▼────┐         │
              │         │  FAISS  │         │
              │         │   RAG   │         │
              │         │ Index   │         │
              │         └─────────┘         │
              │                             │
     ┌────────▼─────────────────────────────▼───┐
     │            Transaction Store              │
     │     (Mock data / Production: family fintech │
     │      transaction API)                     │
     └──────────────────────────────────────────┘
```

## State Flow

LangGraph manages a `CoachState` TypedDict that flows through all nodes:

```python
class CoachState(TypedDict):
    kid_id: str
    profile: Dict           # Kid's profile, age, goals
    transactions: List      # Raw transaction history
    analysis: Optional[Dict]     # Output of Spending Analyzer
    nudges: Optional[List]       # Output of Nudge Generator
    parent_summary: Optional[Dict]  # Output of Parent Summarizer
    errors: List[str]
    stage: str              # Current pipeline stage
```

## Conditional Routing

The graph uses conditional edges for smart routing:

1. **After analysis**: If no actionable insights detected → skip nudge generation, go straight to parent summary
2. **After nudges**: If errors → terminate early with partial results
3. **All paths converge** at parent summary for final output

## RAG Pipeline

**Purpose**: Attach relevant financial literacy content to coaching nudges so kids learn concepts in context.

**Implementation**:
- Knowledge base: 12 curated financial literacy concepts (budgeting, compound growth, needs vs wants, etc.)
- Each concept tagged with age range, keywords, and related spending categories
- Retrieval: Keyword-matching with category boosting (lightweight, no external embedding service needed)
- Age filtering: Content filtered by kid's age bracket before ranking

**Production upgrade path**:
- Replace keyword matching with sentence-transformers embeddings
- Store in FAISS or Pinecone for vector similarity search
- Expand knowledge base to 100+ concepts from existing educational content libraries

## API Design

```
GET  /api/profiles          → List all kid profiles
GET  /api/coach/{kid_id}    → Run full coaching pipeline
GET  /api/transactions/{kid_id}?days=30  → Get transaction history
GET  /api/health            → Service health check
GET  /                      → Demo UI
```

## Security Considerations (Production)

The job description emphasizes AI agent security. Here's how this would be hardened:

1. **Delegated Access**: Parent OAuth token authorizes agent to access kid's data. Agent cannot initiate transactions.
2. **Token Exchange**: API-to-API communication uses short-lived JWT tokens with scoped permissions (read-only transaction access).
3. **User Verification**: Every coaching action (like adjusting a spending limit) requires parent approval via push notification.
4. **Audit Trail**: All agent decisions logged with reasoning chain for compliance.
5. **Content Safety**: Nudge content filtered for age-appropriateness before delivery.

## Age-Adaptive Design

The system adapts across three brackets:

| Bracket | Ages | Tone | Complexity | Example |
|---------|------|------|-----------|---------|
| Young   | 8-10 | Playful, emoji-heavy, gamified | Simple sentences, 1-2 concepts | "Your gaming bucket is overflowing!" |
| Tween   | 11-13 | Relatable, encouraging | Moderate detail, examples | "Try picking your ONE favorite purchase" |
| Teen    | 14-17 | Direct, respectful, mature | Full context, trade-offs | "Consider the opportunity cost with your PS5 goal" |

## Production Deployment Path

1. **Replace mock data** with production transaction API
2. **Add LLM layer** for dynamic nudge generation (currently template-based for demo reliability)
3. **Deploy on AWS** with SageMaker for model serving, Lambda for API
4. **Add evaluation framework** for nudge quality scoring
5. **Integrate push notifications** for real-time nudge delivery
6. **A/B testing** on nudge effectiveness (engagement, savings rate improvement)
