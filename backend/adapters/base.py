"""Adapter interfaces — the integration seam.

These abstract base classes define the *only* contract the BUDZ experience
layer relies on. Mock and live implementations both honour it, so the rest
of the app never knows (or cares) whether it is talking to seeded data or to
Foodics/Paymob in production.

Foodics is the source of truth for menu, orders, inventory and loyalty.
Postgres holds only BUDZ-specific data (users, subscriptions, referrals,
gamification, content) — never a second copy of the menu.
"""
from abc import ABC, abstractmethod


class FoodicsAdapter(ABC):
    """Everything the app needs from the restaurant OS."""

    @abstractmethod
    def get_menu(self):
        """Return categories -> products (with modifiers/options) for the app.

        Shape:
            [
              {
                "category": "Coffee",
                "daypart": ["am", "all"],
                "items": [
                  {
                    "id": "...", "name_en": "...", "name_ar": "...",
                    "price": 90, "image": "...", "tags": ["bestseller"],
                    "modifiers": [
                      {"name_en": "Milk", "type": "single",
                       "options": [{"name_en": "Oat", "price": 20}, ...]}
                    ]
                  }
                ]
              }, ...
            ]
        """

    @abstractmethod
    def create_order(self, order: dict) -> dict:
        """Push an order into Foodics so kitchen + reporting stay unified.

        Returns ``{"foodics_order_id": str, "status": str, "total": float}``.
        """

    @abstractmethod
    def get_order_status(self, foodics_order_id: str) -> dict:
        """Return ``{"status": "received|making|ready|completed"}``."""

    @abstractmethod
    def get_inventory(self) -> dict:
        """Return ``{product_id: available_bool}`` for 86'ing sold-out items."""


class PaymentAdapter(ABC):
    """Everything the app needs from the payment provider."""

    @abstractmethod
    def create_intent(self, amount: float, method: str, meta: dict) -> dict:
        """Create a payment intention.

        Returns ``{"intent_id": str, "status": str, "checkout_url": str|None}``.
        """

    @abstractmethod
    def confirm(self, intent_id: str) -> dict:
        """Confirm/settle a payment. Returns ``{"intent_id", "status", "paid"}``."""
