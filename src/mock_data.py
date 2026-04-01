"""
Mock transaction data generator for Smart Money Coach.
Generates realistic kid/teen spending patterns for demo purposes.
"""

import random
from datetime import datetime, timedelta
from typing import List, Dict
import json


MERCHANT_CATEGORIES = {
    "gaming": {
        "merchants": ["Roblox", "Steam", "PlayStation Store", "Nintendo eShop", "Xbox Store", "Epic Games"],
        "avg_range": (2.99, 29.99),
        "emoji": "🎮"
    },
    "food": {
        "merchants": ["McDonald's", "Chick-fil-A", "Starbucks", "Chipotle", "Subway", "Wendy's", "Taco Bell"],
        "avg_range": (4.50, 18.00),
        "emoji": "🍔"
    },
    "shopping": {
        "merchants": ["Amazon", "Target", "Walmart", "Nike Store", "H&M", "Shein"],
        "avg_range": (8.00, 65.00),
        "emoji": "🛍️"
    },
    "entertainment": {
        "merchants": ["Netflix", "Spotify", "AMC Theatres", "Cinemark", "Apple Music", "YouTube Premium"],
        "avg_range": (5.99, 15.99),
        "emoji": "🎬"
    },
    "education": {
        "merchants": ["Amazon Books", "Barnes & Noble", "Udemy", "School Store", "Art Supply Store"],
        "avg_range": (5.00, 35.00),
        "emoji": "📚"
    },
    "transport": {
        "merchants": ["Uber", "Lyft", "Gas Station", "Bus Pass"],
        "avg_range": (3.00, 25.00),
        "emoji": "🚗"
    }
}


KID_PROFILES = [
    {
        "id": "kid_001",
        "name": "Emma",
        "age": 14,
        "allowance_weekly": 25.00,
        "savings_goal": {"name": "PS5", "target": 499.99, "saved": 312.50},
        "spending_personality": "impulsive_gamer",
        "top_categories": ["gaming", "food", "entertainment"]
    },
    {
        "id": "kid_002",
        "name": "Jake",
        "age": 11,
        "allowance_weekly": 15.00,
        "savings_goal": {"name": "New Bike", "target": 250.00, "saved": 180.00},
        "spending_personality": "cautious_saver",
        "top_categories": ["food", "education", "entertainment"]
    },
    {
        "id": "kid_003",
        "name": "Sofia",
        "age": 16,
        "allowance_weekly": 40.00,
        "savings_goal": {"name": "Concert Tickets", "target": 350.00, "saved": 95.00},
        "spending_personality": "social_spender",
        "top_categories": ["food", "shopping", "entertainment"]
    }
]


def generate_transactions(kid_profile: Dict, days: int = 30) -> List[Dict]:
    """Generate realistic transactions for a kid profile."""
    transactions = []
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)

    current_date = start_date
    while current_date <= end_date:
        # Kids spend more on weekends
        is_weekend = current_date.weekday() >= 5
        daily_tx_count = random.randint(1, 4) if is_weekend else random.randint(0, 2)

        for _ in range(daily_tx_count):
            # Weight toward their top categories
            if random.random() < 0.7:
                category = random.choice(kid_profile["top_categories"])
            else:
                category = random.choice(list(MERCHANT_CATEGORIES.keys()))

            cat_info = MERCHANT_CATEGORIES[category]
            merchant = random.choice(cat_info["merchants"])
            low, high = cat_info["avg_range"]
            amount = round(random.uniform(low, high), 2)

            # Impulsive spenders occasionally make larger purchases
            if kid_profile["spending_personality"] == "impulsive_gamer" and random.random() < 0.15:
                amount = round(amount * random.uniform(1.5, 2.5), 2)

            # Cautious savers sometimes skip purchases
            if kid_profile["spending_personality"] == "cautious_saver" and random.random() < 0.3:
                continue

            hour = random.randint(8, 21)
            minute = random.randint(0, 59)
            tx_time = current_date.replace(hour=hour, minute=minute)

            transactions.append({
                "id": f"tx_{len(transactions):04d}",
                "kid_id": kid_profile["id"],
                "date": tx_time.isoformat(),
                "merchant": merchant,
                "category": category,
                "amount": amount,
                "emoji": cat_info["emoji"],
                "day_of_week": tx_time.strftime("%A"),
                "is_weekend": is_weekend
            })

        current_date += timedelta(days=1)

    return sorted(transactions, key=lambda x: x["date"], reverse=True)


def get_spending_summary(transactions: List[Dict]) -> Dict:
    """Calculate spending summary from transactions."""
    total = sum(tx["amount"] for tx in transactions)
    by_category = {}
    for tx in transactions:
        cat = tx["category"]
        if cat not in by_category:
            by_category[cat] = {"total": 0, "count": 0, "emoji": tx["emoji"]}
        by_category[cat]["total"] = round(by_category[cat]["total"] + tx["amount"], 2)
        by_category[cat]["count"] += 1

    # Calculate weekly averages
    if transactions:
        date_range = (
            datetime.fromisoformat(transactions[-1]["date"]) -
            datetime.fromisoformat(transactions[0]["date"])
        )
        weeks = max(abs(date_range.days) / 7, 1)
    else:
        weeks = 1

    weekly_avg = round(total / weeks, 2)

    # Sort categories by total spend
    sorted_categories = dict(
        sorted(by_category.items(), key=lambda x: x[1]["total"], reverse=True)
    )

    return {
        "total_spent": round(total, 2),
        "transaction_count": len(transactions),
        "weekly_average": weekly_avg,
        "by_category": sorted_categories,
        "top_merchant": max(
            set(tx["merchant"] for tx in transactions),
            key=lambda m: sum(tx["amount"] for tx in transactions if tx["merchant"] == m)
        ) if transactions else None
    }


def get_weekly_transactions(transactions: List[Dict], weeks_ago: int = 0) -> List[Dict]:
    """Get transactions for a specific week."""
    now = datetime.now()
    week_start = now - timedelta(days=now.weekday() + 7 * weeks_ago)
    week_end = week_start + timedelta(days=7)

    return [
        tx for tx in transactions
        if week_start <= datetime.fromisoformat(tx["date"]) < week_end
    ]


def detect_patterns(transactions: List[Dict], kid_profile: Dict) -> List[Dict]:
    """Detect spending patterns and anomalies."""
    patterns = []

    this_week = get_weekly_transactions(transactions, 0)
    last_week = get_weekly_transactions(transactions, 1)

    this_week_total = sum(tx["amount"] for tx in this_week)
    last_week_total = sum(tx["amount"] for tx in last_week)

    # Spending increase detection
    if last_week_total > 0:
        change_pct = ((this_week_total - last_week_total) / last_week_total) * 100
        if change_pct > 30:
            patterns.append({
                "type": "spending_spike",
                "severity": "warning",
                "message": f"Spending up {change_pct:.0f}% vs last week (${this_week_total:.2f} vs ${last_week_total:.2f})",
                "data": {"this_week": this_week_total, "last_week": last_week_total, "change_pct": round(change_pct)}
            })

    # Category dominance
    if this_week:
        cat_totals = {}
        for tx in this_week:
            cat_totals[tx["category"]] = cat_totals.get(tx["category"], 0) + tx["amount"]
        if cat_totals:
            top_cat = max(cat_totals, key=cat_totals.get)
            top_pct = (cat_totals[top_cat] / this_week_total * 100) if this_week_total > 0 else 0
            if top_pct > 50:
                patterns.append({
                    "type": "category_dominance",
                    "severity": "info",
                    "message": f"{MERCHANT_CATEGORIES[top_cat]['emoji']} {top_cat.title()} is {top_pct:.0f}% of this week's spending",
                    "data": {"category": top_cat, "percentage": round(top_pct)}
                })

    # Savings goal progress
    goal = kid_profile.get("savings_goal", {})
    if goal:
        progress = (goal["saved"] / goal["target"]) * 100
        weekly_allowance = kid_profile["allowance_weekly"]
        weekly_saving_rate = max(weekly_allowance - (this_week_total if this_week else 0), 0)
        remaining = goal["target"] - goal["saved"]
        weeks_to_goal = remaining / weekly_saving_rate if weekly_saving_rate > 0 else float('inf')

        if weeks_to_goal < float('inf'):
            patterns.append({
                "type": "savings_progress",
                "severity": "positive",
                "message": f"At current pace, {goal['name']} goal ({progress:.0f}% done) reached in ~{weeks_to_goal:.0f} weeks",
                "data": {"goal_name": goal["name"], "progress_pct": round(progress), "weeks_remaining": round(weeks_to_goal)}
            })
        else:
            patterns.append({
                "type": "savings_stall",
                "severity": "warning",
                "message": f"{goal['name']} savings stalled — spending exceeds allowance this week",
                "data": {"goal_name": goal["name"], "progress_pct": round(progress)}
            })

    # Low balance warning
    balance = (kid_profile["allowance_weekly"] * 4) - this_week_total
    if balance < kid_profile["allowance_weekly"] * 0.3:
        patterns.append({
            "type": "low_balance",
            "severity": "warning",
            "message": f"Balance getting low — ~${balance:.2f} remaining this month",
            "data": {"balance": round(balance, 2)}
        })

    return patterns


# Generate all demo data
def get_demo_data():
    """Generate complete demo dataset."""
    all_data = {}
    for kid in KID_PROFILES:
        transactions = generate_transactions(kid, days=30)
        summary = get_spending_summary(transactions)
        patterns = detect_patterns(transactions, kid)
        all_data[kid["id"]] = {
            "profile": kid,
            "transactions": transactions,
            "summary": summary,
            "patterns": patterns
        }
    return all_data


if __name__ == "__main__":
    data = get_demo_data()
    for kid_id, kid_data in data.items():
        print(f"\n{'='*50}")
        print(f"📊 {kid_data['profile']['name']} (age {kid_data['profile']['age']})")
        print(f"   Total spent: ${kid_data['summary']['total_spent']}")
        print(f"   Transactions: {kid_data['summary']['transaction_count']}")
        print(f"   Weekly avg: ${kid_data['summary']['weekly_average']}")
        print(f"   Patterns:")
        for p in kid_data["patterns"]:
            print(f"     {'⚠️' if p['severity'] == 'warning' else 'ℹ️' if p['severity'] == 'info' else '✅'} {p['message']}")
