"""
Nudge Generator Agent.
Creates age-appropriate, encouraging coaching messages
based on spending patterns and financial literacy RAG content.
"""

from typing import Dict, List, Optional
from rag_pipeline import FinancialLiteracyRAG


class NudgeGenerator:
    """
    Generates personalized financial coaching nudges for kids.
    Adapts tone and complexity based on age bracket.
    """

    AGE_BRACKETS = {
        "young": (8, 10),    # Simple, gamified, emoji-heavy
        "tween": (11, 13),   # More detail, relatable examples
        "teen": (14, 17)     # Mature tone, real-world context
    }

    def __init__(self):
        self.rag = FinancialLiteracyRAG()

    def _get_age_bracket(self, age: int) -> str:
        for bracket, (low, high) in self.AGE_BRACKETS.items():
            if low <= age <= high:
                return bracket
        return "teen"

    def generate_nudges(
        self,
        analysis: Dict,
        profile: Dict,
        max_nudges: int = 3
    ) -> List[Dict]:
        """
        Generate coaching nudges based on spending analysis.

        Args:
            analysis: Output from SpendingAnalyzer.analyze()
            profile: Kid profile dict
            max_nudges: Maximum number of nudges to generate

        Returns:
            List of nudge dicts with message, type, and teaching content
        """
        age = profile.get("age", 14)
        name = profile.get("name", "there")
        bracket = self._get_age_bracket(age)
        insights = analysis.get("insights", [])
        nudges = []

        for insight in insights[:max_nudges]:
            nudge = self._create_nudge(insight, profile, bracket)
            if nudge:
                # Attach relevant financial literacy content
                rag_results = self.rag.get_concept_by_pattern(
                    insight["type"], kid_age=age
                )
                if rag_results:
                    nudge["teaching_moment"] = {
                        "title": rag_results[0]["title"],
                        "content": self._adapt_content(rag_results[0]["content"], bracket),
                        "concept_id": rag_results[0]["id"]
                    }
                nudges.append(nudge)

        return nudges

    def _create_nudge(self, insight: Dict, profile: Dict, bracket: str) -> Optional[Dict]:
        """Create a single nudge from an insight."""
        name = profile.get("name", "there")
        insight_type = insight["type"]

        # --- Over Budget Nudge ---
        if insight_type == "over_budget":
            category = insight.get("category", "spending")
            if bracket == "young":
                message = f"Hey {name}! 🎮 Looks like your {category} bucket is overflowing! Can you think of one {category} thing you could skip this week to keep your money balanced?"
                cta = "Let's play the budget balancing game!"
            elif bracket == "tween":
                message = f"Heads up {name} — your {category} spending went a bit over this month. No stress, it happens! Try picking your ONE favorite {category} purchase and skipping the rest."
                cta = "Want to set a spending limit for this category?"
            else:
                message = f"{name}, your {category} spending is over budget. Consider the opportunity cost — that extra spend could've gone toward your {profile.get('savings_goal', {}).get('name', 'savings goal')}."
                cta = "Tap to see what this could look like in your savings"

            return {
                "type": "coaching",
                "priority": insight["priority"],
                "tone": "encouraging",
                "message": message,
                "cta": cta,
                "category": category
            }

        # --- Velocity Warning Nudge ---
        elif insight_type == "velocity_warning":
            change = insight["message"]
            if bracket == "young":
                message = f"Whoa {name}! 🚀 Your spending is going super fast this week! Maybe slow down a little so your money lasts longer?"
                cta = "Can you go one day without spending?"
            elif bracket == "tween":
                message = f"{name}, you're on track to spend more this week than last. That's okay sometimes, but check if there's anything you can wait on."
                cta = "Try the 24-hour rule on your next purchase"
            else:
                message = f"{name}, spending velocity is up this week. If this keeps up, you might not have enough for the rest of the month. Worth a quick review."
                cta = "View your weekly spending breakdown"

            return {
                "type": "awareness",
                "priority": insight["priority"],
                "tone": "neutral",
                "message": message,
                "cta": cta
            }

        # --- Savings Update Nudge ---
        elif insight_type == "savings_update":
            goal = profile.get("savings_goal", {})
            if not goal:
                return None

            progress = (goal["saved"] / goal["target"]) * 100
            remaining = goal["target"] - goal["saved"]

            if bracket == "young":
                message = f"🎯 {name}, you're {progress:.0f}% of the way to your {goal['name']}! Only ${remaining:.2f} to go! You're doing amazing!"
                cta = "Watch your progress bar grow! 📊"
            elif bracket == "tween":
                message = f"Nice progress on your {goal['name']} goal, {name}! You're {progress:.0f}% there. Keep saving and you'll have it before you know it."
                cta = f"Save ${remaining/4:.2f}/week to hit your goal in ~4 weeks"
            else:
                message = f"{name}, your {goal['name']} fund is at {progress:.0f}%. At your current saving rate, here's how the timeline looks."
                cta = "See projected timeline"

            return {
                "type": "motivation",
                "priority": insight["priority"],
                "tone": "encouraging",
                "message": message,
                "cta": cta,
                "goal_progress": progress
            }

        # --- Positive Reinforcement ---
        elif insight_type == "positive":
            if bracket == "young":
                message = f"🌟 AMAZING, {name}! You spent less this week than last week! You're a money superstar! 🦸"
                cta = "Earn your 'Smart Spender' badge!"
            elif bracket == "tween":
                message = f"Hey {name}, just wanted to say — you spent less this week. That takes real self-control. Keep it up! 💪"
                cta = "Move the extra to savings?"
            else:
                message = f"Good discipline this week, {name}. Spending down from last week. Small wins compound into big results."
                cta = "See your 4-week spending trend"

            return {
                "type": "reinforcement",
                "priority": "low",
                "tone": "positive",
                "message": message,
                "cta": cta
            }

        return None

    def _adapt_content(self, content: str, bracket: str) -> str:
        """Simplify content for younger age brackets."""
        if bracket == "young":
            # Truncate and simplify for young kids
            sentences = content.split(". ")
            return ". ".join(sentences[:2]) + "."
        elif bracket == "tween":
            sentences = content.split(". ")
            return ". ".join(sentences[:3]) + "."
        return content

    def generate_weekly_nudge_plan(
        self,
        analysis: Dict,
        profile: Dict
    ) -> Dict:
        """
        Generate a structured weekly nudge plan.
        Spreads nudges across the week to avoid notification fatigue.
        """
        nudges = self.generate_nudges(analysis, profile, max_nudges=5)

        plan = {
            "kid_id": profile["id"],
            "kid_name": profile["name"],
            "week_of": "current",
            "schedule": []
        }

        days = ["Monday", "Wednesday", "Friday", "Saturday", "Sunday"]
        for i, nudge in enumerate(nudges):
            plan["schedule"].append({
                "day": days[i % len(days)],
                "time": "after_school" if i < 3 else "morning",
                "nudge": nudge
            })

        return plan


if __name__ == "__main__":
    from mock_data import KID_PROFILES, generate_transactions
    from spending_analyzer import SpendingAnalyzer

    analyzer = SpendingAnalyzer()
    generator = NudgeGenerator()

    for kid in KID_PROFILES:
        txs = generate_transactions(kid, days=30)
        analysis = analyzer.analyze(txs, kid)
        nudges = generator.generate_nudges(analysis, kid)

        print(f"\n{'='*50}")
        print(f"💬 Nudges for {kid['name']} (age {kid['age']}):")
        for nudge in nudges:
            print(f"\n  [{nudge['type'].upper()}] {nudge['message']}")
            print(f"  → CTA: {nudge['cta']}")
            if "teaching_moment" in nudge:
                print(f"  📘 Learn: {nudge['teaching_moment']['title']}")
