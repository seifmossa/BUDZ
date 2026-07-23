"""Loyalty endpoints — points wallet + earn/burn preview.

Mirrors the economics in docs/02_Strategy.md. Points earn per EGP; burn is
steered toward high-margin items (coffee/matcha/bakery) in the app UI.
"""
from flask import Blueprint, jsonify, request

from backend.config import Config
from backend.db import get_session
from backend.models import User
from backend.routes.auth import user_from_token

loyalty_bp = Blueprint("loyalty", __name__)


@loyalty_bp.get("/loyalty/wallet")
def wallet():
    token = (request.headers.get("Authorization", "").replace("Bearer ", "")).strip()
    user_id = user_from_token(token)
    if not user_id:
        return jsonify({"error": "auth required"}), 401
    db = get_session()
    user = db.get(User, user_id)
    return jsonify({
        "points_balance": user.points_balance,
        "value_egp": round(user.points_balance * Config.POINTS_REDEEM_VALUE, 2),
        "tier": user.tier,
        "points_per_egp": Config.POINTS_PER_EGP,
        "redeem_value": Config.POINTS_REDEEM_VALUE,
    })


@loyalty_bp.get("/loyalty/preview")
def preview():
    """What a given basket total earns / what N points are worth."""
    total = float(request.args.get("total", 0))
    points = int(request.args.get("points", 0))
    return jsonify({
        "would_earn": int(total * Config.POINTS_PER_EGP),
        "points_value_egp": round(points * Config.POINTS_REDEEM_VALUE, 2),
    })
