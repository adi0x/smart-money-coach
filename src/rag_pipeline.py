"""
RAG Pipeline for financial literacy content.
Retrieves age-appropriate financial concepts based on spending patterns.
"""

import json
import os
import numpy as np
from typing import List, Dict, Optional


# Simple TF-IDF-like retrieval (no external embedding dependencies for demo)
class FinancialLiteracyRAG:
    """Lightweight RAG pipeline for financial literacy content."""

    def __init__(self, knowledge_base_path: str = None):
        if knowledge_base_path is None:
            knowledge_base_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                "data", "financial_literacy.json"
            )

        with open(knowledge_base_path, "r") as f:
            data = json.load(f)

        self.concepts = data["concepts"]
        self._build_index()

    def _build_index(self):
        """Build a simple keyword index for retrieval."""
        self.keyword_index = {}
        for concept in self.concepts:
            for keyword in concept["keywords"]:
                kw = keyword.lower()
                if kw not in self.keyword_index:
                    self.keyword_index[kw] = []
                self.keyword_index[kw].append(concept["id"])

    def _parse_age_range(self, age_group: str) -> tuple:
        """Parse age group string like '8-17' into (min, max)."""
        parts = age_group.split("-")
        return int(parts[0]), int(parts[1])

    def retrieve(
        self,
        query: str,
        kid_age: int = 14,
        top_k: int = 3,
        category_hint: Optional[str] = None
    ) -> List[Dict]:
        """
        Retrieve relevant financial literacy concepts.

        Args:
            query: Search query (spending pattern description, category, etc.)
            kid_age: Age of the kid for filtering age-appropriate content
            top_k: Number of results to return
            category_hint: Optional spending category to boost relevance
        """
        query_words = set(query.lower().split())

        # Score each concept
        scored = []
        for concept in self.concepts:
            # Age filter
            min_age, max_age = self._parse_age_range(concept["age_group"])
            if kid_age < min_age or kid_age > max_age:
                continue

            # Keyword matching score
            score = 0
            concept_keywords = set(kw.lower() for kw in concept["keywords"])
            content_words = set(concept["content"].lower().split())
            title_words = set(concept["title"].lower().split())

            # Exact keyword matches (highest weight)
            keyword_overlap = query_words & concept_keywords
            score += len(keyword_overlap) * 3

            # Title word matches
            title_overlap = query_words & title_words
            score += len(title_overlap) * 2

            # Content word matches
            content_overlap = query_words & content_words
            score += len(content_overlap) * 0.5

            # Category hint boost
            if category_hint:
                category_mapping = {
                    "gaming": ["impulse", "wants", "spending", "subscription"],
                    "food": ["needs", "wants", "budget", "tracking"],
                    "shopping": ["impulse", "opportunity cost", "wants", "budget"],
                    "entertainment": ["subscription", "wants", "budget"],
                    "education": ["investing", "growth", "earning"],
                    "transport": ["needs", "budget"]
                }
                related_keywords = category_mapping.get(category_hint, [])
                for rk in related_keywords:
                    if rk in concept_keywords or rk in concept["content"].lower():
                        score += 1.5

            if score > 0:
                scored.append((concept, score))

        # Sort by score, return top_k
        scored.sort(key=lambda x: x[1], reverse=True)
        return [item[0] for item in scored[:top_k]]

    def get_concept_by_pattern(self, pattern_type: str, kid_age: int) -> List[Dict]:
        """Get concepts relevant to a detected spending pattern."""
        pattern_queries = {
            "spending_spike": "impulse spending budget tracking awareness",
            "category_dominance": "needs wants budget spending plan balance",
            "savings_progress": "savings goal compound growth motivation",
            "savings_stall": "savings goal budget spending tracking opportunity cost",
            "low_balance": "budget emergency fund tracking spending awareness"
        }

        query = pattern_queries.get(pattern_type, "budget spending saving")
        return self.retrieve(query, kid_age=kid_age, top_k=2)


if __name__ == "__main__":
    rag = FinancialLiteracyRAG()

    print("=== Query: 'gaming spending too much impulse' (age 14) ===")
    results = rag.retrieve("gaming spending too much impulse", kid_age=14, category_hint="gaming")
    for r in results:
        print(f"  📘 {r['title']}: {r['content'][:80]}...")

    print("\n=== Pattern-based: spending_spike (age 11) ===")
    results = rag.get_concept_by_pattern("spending_spike", kid_age=11)
    for r in results:
        print(f"  📘 {r['title']}: {r['content'][:80]}...")
