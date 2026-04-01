# 💰 Smart Money Coach

**A multi-agent AI system for personalized youth financial coaching — built as a portfolio project demonstrating production AI/ML engineering skills for family fintech applications.**

> Kids don't learn money habits from dashboards. They learn from personalized, timely coaching that meets them where they are.

---

## Context

Family fintech apps give kids debit cards and spending tools — but most stop at monitoring. The real gap is **proactive, personalized coaching** that teaches kids financial concepts through their own spending behavior, while giving parents actionable conversation starters instead of raw data.

This project demonstrates how a multi-agent AI system could fill that gap.

## What It Does

A **multi-agent system** built with LangGraph that acts as a personal money coach:

```
┌─────────────────────────────────────────────────┐
│              Smart Money Coach                   │
│                                                  │
│  ┌──────────┐  ┌──────────┐  ┌───────────────┐  │
│  │ Spending  │→ │  Nudge   │→ │    Parent     │  │
│  │ Analyzer  │  │Generator │  │  Summarizer   │  │
│  └──────────┘  └──────────┘  └───────────────┘  │
│       ↑              ↑              ↑            │
│  Transaction    Financial      Kid's Profile     │
│    History      Literacy RAG   & Goals           │
└─────────────────────────────────────────────────┘
```

### Agent 1: Spending Analyzer
Categorizes transactions, detects patterns (spending spikes, category dominance), identifies trends, and checks budget adherence.

### Agent 2: Nudge Generator  
Creates age-appropriate, encouraging coaching messages based on spending patterns. Uses RAG with financial literacy content to teach concepts in context. Adapts tone for ages 8-10, 11-13, and 14-17.

### Agent 3: Parent Summarizer
Generates a weekly digest for parents: spending breakdown, behavioral insights, financial health score, and suggested conversation starters tied to real behavior.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Agent Orchestration | LangGraph (StateGraph with conditional routing) |
| LLM | OpenAI GPT-4o (swappable — currently uses template-based generation for demo reliability) |
| RAG Pipeline | Keyword-indexed financial literacy knowledge base (production: FAISS + sentence-transformers) |
| API | FastAPI |
| Demo UI | React (single-file, standalone) |
| Data | Mock transaction dataset with realistic kid spending patterns |

## Quick Start

```bash
# Clone
git clone https://github.com/adi0x/smart-money-coach.git
cd smart-money-coach

# Install dependencies
pip install -r requirements.txt

# Run the API
cd src && python api.py

# Open the demo UI
# Visit http://localhost:8000
```

## Project Structure

```
smart-money-coach/
├── src/
│   ├── agents.py              # LangGraph multi-agent orchestration
│   ├── spending_analyzer.py   # Transaction categorization & pattern detection
│   ├── nudge_generator.py     # Age-appropriate coaching messages
│   ├── parent_summarizer.py   # Weekly parent digest
│   ├── rag_pipeline.py        # Financial literacy RAG
│   ├── api.py                 # FastAPI endpoints
│   └── mock_data.py           # Realistic transaction generator
├── data/
│   └── financial_literacy.json  # Knowledge base for RAG
├── docs/
│   └── architecture.md         # Technical design document
├── requirements.txt
└── README.md
```

## Key Design Decisions

- **LangGraph over LangChain**: State-based orchestration handles conditional logic (different nudges for different patterns) better than simple chains.
- **Age-adaptive prompting**: Nudge generator adjusts tone and complexity across three brackets (8-10, 11-13, 14-17).
- **Template-based nudges for demo**: Ensures consistent, reliable output without API key dependency. Production version would use LLM generation with guardrails.
- **Lightweight RAG**: Keyword-indexed retrieval with category boosting. No external embedding service needed for demo. Production path: FAISS + sentence-transformers.
- **Mock auth layer**: Demonstrates delegated access patterns (parent authorizes agent to read kid's data, but agent cannot initiate transactions).

## Why This Architecture Matters for Family Fintech

1. **Fills the coaching gap**: Most apps monitor spending. This coaches behavior.
2. **Reduces churn**: Proactive nudges keep families engaged beyond the novelty phase.
3. **Scales the "money talk"**: Parents don't have to figure out what to discuss — the agent surfaces it from real data.
4. **Addresses real user complaints**: Low balance surprises, overspending without awareness, stalled savings goals.
5. **Production-ready patterns**: Multi-agent orchestration, RAG, FastAPI, conditional routing, age-adaptive content safety.

## Production Deployment Path

1. Replace mock data with real transaction API integration
2. Add LLM layer for dynamic nudge generation with content safety filters
3. Deploy on AWS (SageMaker for model serving, Lambda for API)
4. Add evaluation framework for nudge quality scoring
5. Integrate push notifications for real-time delivery
6. A/B testing on nudge effectiveness (engagement rate, savings rate improvement)

---

Built by [Adithi](https://github.com/adi0x) | [Portfolio](https://adithi-p.vercel.app) | [@0x_adithi](https://twitter.com/0x_adithi)
