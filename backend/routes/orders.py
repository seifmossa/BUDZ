"""Order endpoints — create, reorder, live status.

Every app order is pushed into Foodics via the adapter so the kitchen and
Foodics reporting stay unified. BUDZ stores only order metadata (attribution,
daypart, points) in Postgres. Points earn/burn is applied here.
"""
from flask import Blueprint, jsonify, request

from backend.adapters import get_foodics, get_payments
from backend.config import Config
from backend.db import get_session
from backend.models import Gamification, OrderMeta, User
from backend.routes.auth import user_from_token
from backend.routes.menu import current_daypart

orders_bp = Blueprint("orders", __name__)


def _auth(req):
    token = (req.headers.get("Authorization", "").replace("Bearer ", "")).strip()
    return user_from_token(token)


@orders_bp.post("/orders")
def create_order():
    """Create an order: charge (unless cash), push to Foodics, record metadata,
    apply loyalty points. Body:
      {items:[...], total: float, fulfilment: "pickup"|"delivery",
       payment_method: "card"|"wallet"|"instapay"|"cash", redeem_points: int}
    """
    user_id = _auth(request)
    if not user_id:
        return jsonify({"error": "auth required"}), 401

    data = request.get_json(force=True) or {}
    total = float(data.get("total", 0))
    method = data.get("payment_method", "cash")
    redeem = int(data.get("redeem_points", 0))
    fulfilment = data.get("fulfilment", "pickup")

    db = get_session()
    user = db.get(User, user_id)

    # Redeem points (burn) — capped at balance and order value.
    redeem = max(0, min(redeem, user.points_balance))
    discount = redeem * Config.POINTS_REDEEM_VALUE
    payable = max(0, total - discount)

    # Electronic payment via Paymob adapter; cash is settled on pickup.
    payment_status = "cash_on_pickup"
    if method != "cash" and payable > 0:
        pay = get_payments()
        intent = pay.create_intent(payable, method, {"user_id": user_id})
        confirmed = pay.confirm(intent["intent_id"])
        if not confirmed.get("paid"):
            return jsonify({"error": "payment failed"}), 402
        payment_status = "paid"

    # Push to Foodics (source of truth for kitchen + reporting).
    foodics = get_foodics()
    fd = foodics.create_order({"items": data.get("items", []), "total": payable})

    # Loyalty earn on the amount actually paid.
    earned = int(payable * Config.POINTS_PER_EGP)
    user.points_balance = user.points_balance - redeem + earned

    daypart = current_daypart()
    db.add(OrderMeta(
        user_id=user_id, foodics_order_id=fd["foodics_order_id"], channel="app",
        fulfilment=fulfilment, daypart=daypart, total=payable,
        points_earned=earned, points_redeemed=redeem, payment_method=method,
    ))

    # Cross-daypart mechanic bookkeeping.
    g = db.query(Gamification).filter(Gamification.user_id == user_id).first()
    if g:
        if daypart == "am":
            g.am_orders += 1
        else:
            g.pm_orders += 1
        if g.am_orders > 0 and g.pm_orders > 0:
            g.cross_daypart_unlocked = True
    db.commit()

    return jsonify({
        "foodics_order_id": fd["foodics_order_id"],
        "status": fd["status"],
        "payable": payable,
        "payment_status": payment_status,
        "points_earned": earned,
        "points_redeemed": redeem,
        "points_balance": user.points_balance,
    })


@orders_bp.get("/orders/<foodics_order_id>/status")
def order_status(foodics_order_id):
    foodics = get_foodics()
    return jsonify(foodics.get_order_status(foodics_order_id))


@orders_bp.get("/orders/history")
def history():
    user_id = _auth(request)
    if not user_id:
        return jsonify({"error": "auth required"}), 401
    db = get_session()
    rows = (
        db.query(OrderMeta)
        .filter(OrderMeta.user_id == user_id)
        .order_by(OrderMeta.created_at.desc())
        .limit(20)
        .all()
    )
    return jsonify([
        {
            "foodics_order_id": r.foodics_order_id, "total": r.total,
            "daypart": r.daypart, "fulfilment": r.fulfilment,
            "points_earned": r.points_earned, "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ])
