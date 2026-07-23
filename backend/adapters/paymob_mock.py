"""Mock Paymob adapter — instant success for cards/wallets/InstaPay.

Cash-on-pickup is handled by the app as an unpaid-on-create order; this
adapter only models the electronic methods.
"""
import uuid

from backend.adapters.base import PaymentAdapter

_INTENTS = {}


class MockPaymentAdapter(PaymentAdapter):
    def create_intent(self, amount: float, method: str, meta: dict) -> dict:
        iid = f"PM-{uuid.uuid4().hex[:8].upper()}"
        _INTENTS[iid] = {"amount": amount, "method": method, "paid": False}
        # In the mock there is no hosted page; the app confirms immediately.
        return {"intent_id": iid, "status": "pending", "checkout_url": None}

    def confirm(self, intent_id: str) -> dict:
        rec = _INTENTS.get(intent_id)
        if not rec:
            return {"intent_id": intent_id, "status": "not_found", "paid": False}
        rec["paid"] = True
        return {"intent_id": intent_id, "status": "paid", "paid": True}
