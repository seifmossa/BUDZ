"""Adapter factory — the single place that decides mock vs live.

Nothing else in the app imports a concrete adapter. Routes call
``get_foodics()`` / ``get_payments()`` and receive whatever the config
selected. Flipping ``USE_MOCK`` is the entire migration to production
integrations (given credentials).
"""
from backend.config import Config


def get_foodics():
    if Config.USE_MOCK:
        from backend.adapters.foodics_mock import MockFoodicsAdapter
        return MockFoodicsAdapter()
    from backend.adapters.foodics_live import LiveFoodicsAdapter
    return LiveFoodicsAdapter()


def get_payments():
    if Config.USE_MOCK:
        from backend.adapters.paymob_mock import MockPaymentAdapter
        return MockPaymentAdapter()
    from backend.adapters.paymob_live import LivePaymentAdapter
    return LivePaymentAdapter()
