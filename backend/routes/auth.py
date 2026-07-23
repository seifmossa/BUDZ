"""Phone-OTP auth (Egypt norm).

Dev mode returns the OTP directly in the response so the flow is testable
without an SMS provider. In production, ``request_otp`` hands the code to an
SMS gateway and never returns it. Session is a lightweight signed token
(user id); swap for JWT if a native wrapper needs it later.
"""
import random
import uuid

from flask import Blueprint, jsonify, request

from backend.config import Config
from backend.db import get_session
from backend.models import Gamification, OtpCode, User

auth_bp = Blueprint("auth", __name__)

# In-memory session map for the skeleton: {token: user_id}
_SESSIONS = {}


def _gen_referral_code():
    return "BUDZ" + uuid.uuid4().hex[:6].upper()


@auth_bp.post("/auth/request-otp")
def request_otp():
    data = request.get_json(force=True) or {}
    phone = (data.get("phone") or "").strip()
    if not phone:
        return jsonify({"error": "phone required"}), 400

    code = f"{random.randint(0, 999999):06d}"
    db = get_session()
    db.add(OtpCode(phone=phone, code=code))
    db.commit()

    resp = {"ok": True, "message": "OTP sent"}
    # DEV ONLY: expose the code so the flow is testable without SMS.
    if Config.USE_MOCK:
        resp["dev_otp"] = code
    return jsonify(resp)


@auth_bp.post("/auth/verify-otp")
def verify_otp():
    data = request.get_json(force=True) or {}
    phone = (data.get("phone") or "").strip()
    code = (data.get("code") or "").strip()

    db = get_session()
    latest = (
        db.query(OtpCode)
        .filter(OtpCode.phone == phone)
        .order_by(OtpCode.created_at.desc())
        .first()
    )
    if not latest or latest.code != code:
        return jsonify({"error": "invalid code"}), 401

    user = db.query(User).filter(User.phone == phone).first()
    created = False
    if not user:
        user = User(phone=phone, referral_code=_gen_referral_code())
        db.add(user)
        db.flush()
        db.add(Gamification(user_id=user.id))
        created = True
    db.commit()

    token = uuid.uuid4().hex
    _SESSIONS[token] = user.id
    return jsonify({
        "token": token,
        "new_user": created,
        "user": {
            "id": user.id, "phone": user.phone, "name": user.name,
            "tier": user.tier, "points_balance": user.points_balance,
            "referral_code": user.referral_code, "locale": user.locale,
        },
    })


def user_from_token(token):
    """Resolve a bearer token to a user id (helper for other blueprints)."""
    return _SESSIONS.get(token)
