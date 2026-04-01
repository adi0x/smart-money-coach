"""
Spending Analyzer Agent.
Categorizes transactions, detects patterns, and generates insights.
"""

from typing import Dict, List, Optional
from datetime import datetime, timedelta


class SpendingAnalyzer:
    """Analyzes kid spending patterns and generates structured insights."""

    def __init__(self):
        self.category_budgets = {
            "gaming": 0.20,      # 20% of allowance
            "food": 0.30,        # 30%
            "shopping": 0.25,    # 25%
            "entertainment": 0.15, # 15%
            "education": 0.05,   # 5%
            "transport": 0.05    # 5%
        }

    def analyze(self, transactions: List[Dict], profile: Dict) -> Dict:
        """
        Run full spending analysis for a kid.

        Returns structured analysis with categories, trends, and alerts.
        """
        if not transactions:
            return {"status": "no_data", "message": "No transactions to analyze"}

        weekly_allowance = profile.get("allowance_weekly", 20.0)
        monthly_budget = weekly_allowance * 4

        # Category breakdown
        categories = self._categorize_spending(transactions)

        # Weekly trend
        weekly_trend = self._calculate_weekly_trend(transactions)

        # Budget vs actual
        budget_check = self._check_budget(categories, monthly_budget)

        # Spending velocity (are they spending faster this week?)
        velocity = self._spending_velocity(transactions)

        # Top insights (most impactful observations)
        insights = self._generate_insights(
            categories, weekly_trend, budget_check, velocity, profile
        )

        return {
            "status": "complete",
            "period": "last_30_days",
            "categories": categories,
            "weekly_trend": weekly_trend,
            "budget_check": budget_check,
            "velocity": velocity,
            "insights": insights,
            "total_spent": round(sum(tx["amount"] for tx in transactions), 2),
            "total_transactions": len(transactions)
        }

    def _categorize_spending(self, transactions: List[Dict]) -> Dict:
        """Break down spending by category with percentages."""
        cats = {}
        total = sum(tx["amount"] for tx in transactions)

        for tx in transactions:
            cat = tx["category"]
            if cat not in cats:
                cats[cat] = {
                    "total": 0,
                    "count": 0,
                    "merchants": {},
                    "emoji": tx.get("emoji", "💰")
                }
            cats[cat]["total"] = round(cats[cat]["total"] + tx["amount"], 2)
            cats[cat]["count"] += 1

            merchant = tx["merchant"]
            cats[cat]["merchants"][merchant] = round(
                cats[cat]["merchants"].get(merchant, 0) + tx["amount"], 2
            )

        # Add percentages
        for cat in cats:
            cats[cat]["percentage"] = round((cats[cat]["total"] / total) * 100, 1) if total > 0 else 0
            # Sort merchants by spend
            cats[cat]["top_merchant"] = max(
                cats[cat]["merchants"], key=cats[cat]["merchants"].get
            ) if cats[cat]["merchants"] else None

        return dict(sorted(cats.items(), key=lambda x: x[1]["total"], reverse=True))

    def _calculate_weekly_trend(self, transactions: List[Dict]) -> List[Dict]:
        """Calculate spending per week for trend analysis."""
        weeks = {}
        for tx in transactions:
            tx_date = datetime.fromisoformat(tx["date"])
            week_key = tx_date.strftime("%Y-W%W")
            week_start = tx_date - timedelta(days=tx_date.weekday())

            if week_key not in weeks:
                weeks[week_key] = {
                    "week": week_key,
                    "start_date": week_start.strftime("%b %d"),
                    "total": 0,
                    "count": 0
                }
            weeks[week_key]["total"] = round(weeks[week_key]["total"] + tx["amount"], 2)
            weeks[week_key]["count"] += 1

        return sorted(weeks.values(), key=lambda x: x["week"])

    def _check_budget(self, categories: Dict, monthly_budget: float) -> Dict:
        """Compare actual spending against suggested budget."""
        results = {}
        for cat, data in categories.items():
            suggested = round(monthly_budget * self.category_budgets.get(cat, 0.1), 2)
            actual = data["total"]
            status = "on_track" if actual <= suggested else "over_budget"
            overage = round(max(actual - suggested, 0), 2)

            results[cat] = {
                "suggested": suggested,
                "actual": actual,
                "status": status,
                "overage": overage,
                "percentage_used": round((actual / suggested) * 100, 1) if suggested > 0 else 0
            }

        return results

    def _spending_velocity(self, transactions: List[Dict]) -> Dict:
        """Calculate how fast money is being spent this week vs last."""
        now = datetime.now()
        this_week_start = now - timedelta(days=now.weekday())
        last_week_start = this_week_start - timedelta(days=7)

        this_week = [
            tx for tx in transactions
            if datetime.fromisoformat(tx["date"]) >= this_week_start
        ]
        last_week = [
            tx for tx in transactions
            if last_week_start <= datetime.fromisoformat(tx["date"]) < this_week_start
        ]

        this_total = sum(tx["amount"] for tx in this_week)
        last_total = sum(tx["amount"] for tx in last_week)

        days_into_week = max((now - this_week_start).days, 1)
        projected_weekly = round((this_total / days_into_week) * 7, 2)

        if last_total > 0:
            change = round(((projected_weekly - last_total) / last_total) * 100, 1)
        else:
            change = 0

        return {
            "this_week_so_far": round(this_total, 2),
            "last_week_total": round(last_total, 2),
            "projected_this_week": projected_weekly,
            "week_over_week_change": change,
            "trend": "increasing" if change > 10 else "decreasing" if change < -10 else "stable"
        }

    def _generate_insights(
        self,
        categories: Dict,
        weekly_trend: List[Dict],
        budget_check: Dict,
        velocity: Dict,
        profile: Dict
    ) -> List[Dict]:
        """Generate the top actionable insights."""
        insights = []

        # Over-budget categories
        for cat, check in budget_check.items():
            if check["status"] == "over_budget" and check["overage"] > 5:
                insights.append({
                    "type": "over_budget",
                    "priority": "high",
                    "category": cat,
                    "message": f"{categories[cat]['emoji']} {cat.title()} spending is ${check['overage']:.2f} over budget this month",
                    "suggestion": f"Try the 24-hour rule before your next {cat} purchase"
                })

        # Spending velocity warning
        if velocity["trend"] == "increasing" and velocity["week_over_week_change"] > 25:
            insights.append({
                "type": "velocity_warning",
                "priority": "medium",
                "message": f"On track to spend {velocity['week_over_week_change']:.0f}% more this week than last",
                "suggestion": "Check if there are any big purchases you can push to next week"
            })

        # Savings goal check
        goal = profile.get("savings_goal", {})
        if goal:
            remaining = goal["target"] - goal["saved"]
            progress = (goal["saved"] / goal["target"]) * 100
            insights.append({
                "type": "savings_update",
                "priority": "medium" if progress < 50 else "low",
                "message": f"🎯 {goal['name']} goal: {progress:.0f}% complete (${remaining:.2f} to go)",
                "suggestion": f"Save ${remaining / 4:.2f}/week to reach your goal in about a month"
            })

        # Positive reinforcement
        if velocity["trend"] == "decreasing":
            insights.append({
                "type": "positive",
                "priority": "low",
                "message": "🌟 Great job! You're spending less than last week",
                "suggestion": "Consider moving the difference to your savings goal"
            })

        return sorted(insights, key=lambda x: {"high": 0, "medium": 1, "low": 2}[x["priority"]])


if __name__ == "__main__":
    from mock_data import KID_PROFILES, generate_transactions

    for kid in KID_PROFILES[:1]:
        txs = generate_transactions(kid, days=30)
        analyzer = SpendingAnalyzer()
        result = analyzer.analyze(txs, kid)

        print(f"\n📊 Analysis for {kid['name']}:")
        print(f"   Total: ${result['total_spent']} across {result['total_transactions']} transactions")
        print(f"\n   Top Insights:")
        for insight in result["insights"]:
            print(f"   [{insight['priority'].upper()}] {insight['message']}")
            print(f"         💡 {insight['suggestion']}")
