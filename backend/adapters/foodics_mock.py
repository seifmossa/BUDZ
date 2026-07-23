"""Mock Foodics adapter — seeded menu + in-memory order lifecycle.

Lets the whole app run with zero external dependencies. Orders are held in
a module-level dict and their status advances over time so the live-status
pickup flow (received -> making -> ready) is demonstrable end-to-end.
"""
import json
import os
import time
import uuid

from backend.adapters.base import FoodicsAdapter

_DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "menu_seed.json")

# In-memory order store: {foodics_order_id: {"created": ts, "total": float}}
_ORDERS = {}

# Status timeline (seconds after creation) — compressed for demo purposes.
_TIMELINE = [(0, "received"), (30, "making"), (120, "ready"), (600, "completed")]


class MockFoodicsAdapter(FoodicsAdapter):
    def __init__(self):
        with open(_DATA_PATH, "r", encoding="utf-8") as fh:
            self._menu = json.load(fh)

    def get_menu(self):
        return self._menu.get("categories", [])

    def create_order(self, order: dict) -> dict:
        oid = f"FD-{uuid.uuid4().hex[:8].upper()}"
        _ORDERS[oid] = {"created": time.time(), "total": order.get("total", 0)}
        return {"foodics_order_id": oid, "status": "received", "total": order.get("total", 0)}

    def get_order_status(self, foodics_order_id: str) -> dict:
        rec = _ORDERS.get(foodics_order_id)
        if not rec:
            return {"status": "unknown"}
        elapsed = time.time() - rec["created"]
        status = "received"
        for after, label in _TIMELINE:
            if elapsed >= after:
                status = label
        return {"status": status}

    def get_inventory(self) -> dict:
        # Everything in stock in the mock. Real adapter reads Foodics inventory.
        inv = {}
        for cat in self._menu.get("categories", []):
            for item in cat.get("items", []):
                inv[item["id"]] = True
        return inv
