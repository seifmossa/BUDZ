"""Live Foodics adapter — STUB.

This is the "real later" half of the seam. Each method documents the exact
Foodics v5 endpoint to call and the shape to map into the app's contract
(see docs/04_Integration_Runbook.md). Until credentials + mapping are in
place, every method raises loudly so misconfiguration is impossible to miss.

To go live: set USE_MOCK=false and FOODICS_API_TOKEN, then implement the
TODOs below. No other file in the app needs to change.
"""
import requests

from backend.adapters.base import FoodicsAdapter
from backend.config import Config


class _NotConfigured(RuntimeError):
    pass


class LiveFoodicsAdapter(FoodicsAdapter):
    def __init__(self):
        if not Config.FOODICS_API_TOKEN:
            raise _NotConfigured(
                "FOODICS_API_TOKEN is empty but USE_MOCK=false. "
                "Set credentials in .env or flip USE_MOCK=true. "
                "See docs/04_Integration_Runbook.md."
            )
        self.base = Config.FOODICS_BASE_URL.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {Config.FOODICS_API_TOKEN}",
            "Accept": "application/json",
        })

    def get_menu(self):
        # TODO: GET {base}/products?include=category,modifiers,modifiers.options
        #       Paginate, then map into the app menu shape (see base.py docstring).
        raise NotImplementedError("Map Foodics /products -> app menu shape.")

    def create_order(self, order: dict) -> dict:
        # TODO: POST {base}/orders with branch_id, products[], modifiers[],
        #       type (pickup/delivery), customer, payments[]. Return the id.
        raise NotImplementedError("Map app cart -> Foodics POST /orders.")

    def get_order_status(self, foodics_order_id: str) -> dict:
        # TODO: GET {base}/orders/{id}; map Foodics status -> received|making|ready|completed.
        raise NotImplementedError("Map Foodics order status.")

    def get_inventory(self) -> dict:
        # TODO: GET {base}/inventory_items (or product availability) -> {product_id: bool}
        raise NotImplementedError("Map Foodics inventory -> availability map.")
