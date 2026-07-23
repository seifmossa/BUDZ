"""Owner dashboard metrics — aggregated from OrderMeta.

Powers the Chart.js dashboard. All figures derive from the seeded/real order
metadata so the KPIs defined in docs/02_Strategy.md are demonstrable:
owned-channel order share, frequency, avg ticket, AM->PM cross rate, redemption.
"""
from collections import defaultdict

from flask import Blueprint, jsonify

from backend.db import get_session
from backend.models import Gamification, OrderMeta, Subscription, User

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("/dashboard")
def dashboard():
    db = get_session()
    orders = db.query(OrderMeta).all()
    users = db.query(User).count()
    subs = db.query(Subscription).filter(Subscription.status == "active").count()

    total_orders = len(orders) or 1
    revenue = sum(o.total for o in orders)

    by_channel = defaultdict(lambda: {"count": 0, "revenue": 0.0})
    by_daypart = defaultdict(int)
    redeemed_orders = 0
    for o in orders:
        by_channel[o.channel]["count"] += 1
        by_channel[o.channel]["revenue"] += o.total
        by_daypart[o.daypart or "unknown"] += 1
        if o.points_redeemed > 0:
            redeemed_orders += 1

    app_orders = by_channel["app"]["count"]
    owned_share = round(100 * app_orders / total_orders, 1)

    # AM->PM cross rate: users who ordered in both dayparts / users who ordered.
    cross = db.query(Gamification).filter(Gamification.cross_daypart_unlocked.is_(True)).count()
    any_orders = db.query(Gamification).filter(
        (Gamification.am_orders > 0) | (Gamification.pm_orders > 0)
    ).count() or 1
    cross_rate = round(100 * cross / any_orders, 1)

    avg_ticket = round(revenue / total_orders, 1)
    redemption_rate = round(100 * redeemed_orders / total_orders, 1)
    frequency = round(total_orders / (users or 1), 2)

    return jsonify({
        "kpis": {
            "owned_channel_share_pct": owned_share,
            "orders_per_user": frequency,
            "avg_ticket_egp": avg_ticket,
            "am_pm_cross_rate_pct": cross_rate,
            "redemption_rate_pct": redemption_rate,
            "active_subscriptions": subs,
            "total_users": users,
            "total_orders": len(orders),
            "revenue_egp": round(revenue, 0),
        },
        "channel_mix": [
            {"channel": k, "count": v["count"], "revenue": round(v["revenue"], 0)}
            for k, v in by_channel.items()
        ],
        "daypart_mix": [{"daypart": k, "count": v} for k, v in by_daypart.items()],
    })
