"""
Parent Summarizer Agent.
Generates weekly digest reports for parents with spending insights,
behavioral observations, and suggested conversation starters.
"""

from typing import Dict, List
from datetime import datetime


class ParentSummarizer:
    """Generates parent-facing weekly summary reports."""

    def generate_summary(
        self,
        analysis: Dict,
        profile: Dict,
        nudges: List[Dict]
    ) -> Dict:
        """
        Generate a comprehensive weekly summary for parents.

        Args:
            analysis: Output from SpendingAnalyzer
            profile: Kid profile
            nudges: Generated nudges for the kid

        Returns:
            Structured parent summary
        """
        name = profile["name"]
        age = profile["age"]

        # Build the summary sections
        spending_overview = self._build_spending_overview(analysis, profile)
        behavioral_insights = self._build_behavioral_insights(analysis, profile)
        conversation_starters = self._build_conversation_starters(analysis, profile, nudges)
        action_items = self._build_action_items(analysis, profile)

        return {
            "kid_name": name,
            "kid_age": age,
            "generated_at": datetime.now().isoformat(),
            "period": "This Week",
            "headline": self._generate_headline(analysis, profile),
            "spending_overview": spending_overview,
            "behavioral_insights": behavioral_insights,
            "conversation_starters": conversation_starters,
            "action_items": action_items,
            "nudges_sent": len(nudges),
            "overall_health": self._calculate_health_score(analysis, profile)
        }

    def _generate_headline(self, analysis: Dict, profile: Dict) -> str:
        """Generate a one-line summary headline."""
        velocity = analysis.get("velocity", {})
        trend = velocity.get("trend", "stable")
        total = analysis.get("total_spent", 0)
        name = profile["name"]

        if trend == "decreasing":
            return f"📉 {name} is spending less this week — great progress!"
        elif trend == "increasing" and velocity.get("week_over_week_change", 0) > 30:
            return f"📈 {name}'s spending jumped this week — worth a check-in"
        else:
            return f"📊 {name} had a steady spending week — ${total:.2f} total this month"

    def _build_spending_overview(self, analysis: Dict, profile: Dict) -> Dict:
        """Build the spending breakdown section."""
        categories = analysis.get("categories", {})
        budget_check = analysis.get("budget_check", {})
        velocity = analysis.get("velocity", {})

        category_breakdown = []
        for cat, data in categories.items():
            budget = budget_check.get(cat, {})
            category_breakdown.append({
                "category": cat,
                "emoji": data.get("emoji", "💰"),
                "amount": data["total"],
                "percentage": data["percentage"],
                "transaction_count": data["count"],
                "top_merchant": data.get("top_merchant"),
                "budget_status": budget.get("status", "unknown"),
                "over_by": budget.get("overage", 0)
            })

        return {
            "total_spent": analysis.get("total_spent", 0),
            "total_transactions": analysis.get("total_transactions", 0),
            "weekly_change": velocity.get("week_over_week_change", 0),
            "trend": velocity.get("trend", "stable"),
            "categories": category_breakdown
        }

    def _build_behavioral_insights(self, analysis: Dict, profile: Dict) -> List[Dict]:
        """Generate behavioral observations for parents."""
        insights = []
        categories = analysis.get("categories", {})
        velocity = analysis.get("velocity", {})
        budget_check = analysis.get("budget_check", {})

        # Weekend vs weekday spending
        # (simplified — in production would calculate from transaction dates)
        top_category = list(categories.keys())[0] if categories else None
        if top_category:
            pct = categories[top_category]["percentage"]
            insights.append({
                "type": "spending_pattern",
                "icon": categories[top_category].get("emoji", "💰"),
                "observation": f"{top_category.title()} dominates at {pct:.0f}% of total spending",
                "interpretation": f"{'This is typical for their age group.' if pct < 40 else 'This concentration might be worth discussing.'}"
            })

        # Savings behavior
        goal = profile.get("savings_goal", {})
        if goal:
            progress = (goal["saved"] / goal["target"]) * 100
            if progress > 75:
                insights.append({
                    "type": "savings_positive",
                    "icon": "🎯",
                    "observation": f"{profile['name']} is {progress:.0f}% toward their {goal['name']} goal",
                    "interpretation": "They're showing great commitment to delayed gratification."
                })
            elif progress < 30:
                insights.append({
                    "type": "savings_concern",
                    "icon": "🎯",
                    "observation": f"{goal['name']} goal is only {progress:.0f}% funded",
                    "interpretation": "Current spending patterns may be crowding out savings. A gentle conversation could help."
                })

        # Spending velocity
        if velocity.get("trend") == "increasing":
            insights.append({
                "type": "velocity",
                "icon": "📈",
                "observation": f"Spending pace is up {velocity.get('week_over_week_change', 0):.0f}% vs last week",
                "interpretation": "This could be a one-time thing or the start of a pattern. Worth monitoring next week."
            })

        # Over-budget categories
        over_budget_cats = [
            cat for cat, check in budget_check.items()
            if check.get("status") == "over_budget" and check.get("overage", 0) > 5
        ]
        if over_budget_cats:
            cats_str = ", ".join(over_budget_cats)
            insights.append({
                "type": "budget_alert",
                "icon": "⚠️",
                "observation": f"Over budget in: {cats_str}",
                "interpretation": "Consider adjusting category limits or discussing priorities."
            })

        return insights

    def _build_conversation_starters(
        self,
        analysis: Dict,
        profile: Dict,
        nudges: List[Dict]
    ) -> List[Dict]:
        """Generate age-appropriate conversation starters for parents."""
        starters = []
        age = profile["age"]
        name = profile["name"]
        categories = analysis.get("categories", {})
        goal = profile.get("savings_goal", {})

        # Based on top spending category
        top_cat = list(categories.keys())[0] if categories else None
        if top_cat:
            if age <= 10:
                starters.append({
                    "topic": f"{top_cat.title()} Spending",
                    "opener": f"I noticed you really love {top_cat}! What's your favorite thing you bought this week?",
                    "follow_up": "If you could only pick ONE thing to buy next week, what would it be?",
                    "goal": "Teach prioritization through fun choices"
                })
            elif age <= 13:
                starters.append({
                    "topic": f"{top_cat.title()} Spending",
                    "opener": f"Hey, I saw {top_cat} was your biggest category this month. Are you happy with those purchases?",
                    "follow_up": "What would you do differently if you could go back?",
                    "goal": "Build self-reflection around spending decisions"
                })
            else:
                starters.append({
                    "topic": f"{top_cat.title()} Budget",
                    "opener": f"Let's look at your {top_cat} spending together — not to judge, just to see the patterns.",
                    "follow_up": "How would you want to adjust this for next month?",
                    "goal": "Develop budgeting autonomy"
                })

        # Based on savings goal
        if goal:
            progress = (goal["saved"] / goal["target"]) * 100
            if progress > 50:
                starters.append({
                    "topic": f"{goal['name']} Goal Progress",
                    "opener": f"You're over halfway to your {goal['name']}! How does it feel to see that progress?",
                    "follow_up": "What's your plan to close the gap?",
                    "goal": "Reinforce positive saving behavior"
                })
            else:
                starters.append({
                    "topic": f"{goal['name']} Goal Check-in",
                    "opener": f"How are you feeling about the {goal['name']} goal? Still excited about it?",
                    "follow_up": "Want to brainstorm ways to speed up your savings?",
                    "goal": "Re-engage motivation or adjust the goal"
                })

        # General financial literacy
        starters.append({
            "topic": "Money Chat",
            "opener": "What's one thing about money that confuses you or that you wish you understood better?",
            "follow_up": "Let's figure it out together — I'm still learning too!",
            "goal": "Normalize financial learning as a lifelong journey"
        })

        return starters

    def _build_action_items(self, analysis: Dict, profile: Dict) -> List[Dict]:
        """Suggest specific actions for parents."""
        actions = []
        budget_check = analysis.get("budget_check", {})
        velocity = analysis.get("velocity", {})

        # Adjust spending limits
        over_budget = [
            (cat, check) for cat, check in budget_check.items()
            if check.get("status") == "over_budget"
        ]
        if over_budget:
            actions.append({
                "action": "Review spending limits",
                "description": f"Consider adjusting limits for {', '.join(c for c, _ in over_budget)}",
                "priority": "high"
            })

        # Savings goal boost
        goal = profile.get("savings_goal", {})
        if goal and (goal["saved"] / goal["target"]) < 0.5:
            actions.append({
                "action": "Boost savings",
                "description": f"Set up automatic savings transfer of ${(goal['target'] - goal['saved']) / 8:.2f}/week",
                "priority": "medium"
            })

        # Weekly check-in reminder
        actions.append({
            "action": "Schedule money chat",
            "description": f"A 5-minute weekly check-in with {profile['name']} about their spending and goals",
            "priority": "medium"
        })

        return actions

    def _calculate_health_score(self, analysis: Dict, profile: Dict) -> Dict:
        """Calculate an overall financial health score (0-100)."""
        score = 70  # Start at 70

        # Budget adherence (+/- 15)
        budget_check = analysis.get("budget_check", {})
        over_count = sum(1 for check in budget_check.values() if check.get("status") == "over_budget")
        score -= over_count * 5
        score += (len(budget_check) - over_count) * 3

        # Savings progress (+/- 10)
        goal = profile.get("savings_goal", {})
        if goal:
            progress = (goal["saved"] / goal["target"]) * 100
            if progress > 50:
                score += 10
            elif progress < 20:
                score -= 5

        # Spending trend (+/- 5)
        velocity = analysis.get("velocity", {})
        if velocity.get("trend") == "decreasing":
            score += 5
        elif velocity.get("trend") == "increasing":
            score -= 5

        score = max(0, min(100, score))

        if score >= 80:
            label = "Excellent"
            emoji = "🟢"
        elif score >= 60:
            label = "Good"
            emoji = "🟡"
        else:
            label = "Needs Attention"
            emoji = "🟠"

        return {
            "score": score,
            "label": label,
            "emoji": emoji
        }


if __name__ == "__main__":
    from mock_data import KID_PROFILES, generate_transactions
    from spending_analyzer import SpendingAnalyzer
    from nudge_generator import NudgeGenerator

    analyzer = SpendingAnalyzer()
    nudge_gen = NudgeGenerator()
    summarizer = ParentSummarizer()

    for kid in KID_PROFILES[:1]:
        txs = generate_transactions(kid, days=30)
        analysis = analyzer.analyze(txs, kid)
        nudges = nudge_gen.generate_nudges(analysis, kid)
        summary = summarizer.generate_summary(analysis, kid, nudges)

        print(f"\n{'='*60}")
        print(f"📋 PARENT WEEKLY SUMMARY")
        print(f"{'='*60}")
        print(f"\n{summary['headline']}")
        print(f"Health Score: {summary['overall_health']['emoji']} {summary['overall_health']['score']}/100 ({summary['overall_health']['label']})")
        print(f"\n💬 Conversation Starters:")
        for cs in summary["conversation_starters"]:
            print(f"  Topic: {cs['topic']}")
            print(f"  Say: \"{cs['opener']}\"")
            print(f"  Goal: {cs['goal']}\n")
