"""Menu endpoints — served from the Foodics adapter, daypart-aware."""
from datetime import datetime

from flask import Blueprint, jsonify, request

from backend.adapters import get_foodics

menu_bp = Blueprint("menu", __name__)


def current_daypart(now=None):
    """AM before 15:00, PM after. Breakfast is 9-14 (subset of AM)."""
    now = now or datetime.now()
    return "am" if now.hour < 15 else "pm"


@menu_bp.get("/menu")
def get_menu():
    """Full menu. ``?daypart=am|pm`` filters to categories for that daypart;
    default uses the current time so the home screen leads with the right engine.
    """
    daypart = request.args.get("daypart") or current_daypart()
    foodics = get_foodics()
    categories = foodics.get_menu()
    inventory = foodics.get_inventory()

    for cat in categories:
        for item in cat.get("items", []):
            item["available"] = inventory.get(item["id"], True)

    filtered = [c for c in categories if daypart in c.get("daypart", []) or "all" in c.get("daypart", [])]
    return jsonify({"daypart": daypart, "categories": filtered, "all_categories": categories})
