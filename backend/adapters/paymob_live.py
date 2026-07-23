"""Live Paymob adapter — STUB.

Documents the Paymob Accept flow to implement (see docs/04). Raises loudly
until credentials + implementation exist.
"""
from backend.adapters.base import PaymentAdapter
from backend.config import Config


class _NotConfigured(RuntimeError):
    pass


class LivePaymentAdapter(PaymentAdapter):
    def __init__(self):
        if not Config.PAYMOB_API_KEY:
            raise _NotConfigured(
                "PAYMOB_API_KEY is empty but USE_MOCK=false. "
                "Set credentials in .env or flip USE_MOCK=true. "
                "See docs/04_Integration_Runbook.md."
            )
        self.base = Config.PAYMOB_BASE_URL.rstrip("/")

    def create_intent(self, amount: float, method: str, meta: dict) -> dict:
        # TODO (Paymob Accept):
        #   1) POST /auth/tokens  -> auth token
        #   2) POST /ecommerce/orders -> order id (amount_cents)
        #   3) POST /acceptance/payment_keys with integration_id (card/wallet)
        #      -> payment_key -> build hosted checkout / wallet redirect URL.
        raise NotImplementedError("Implement Paymob payment-key flow.")

    def confirm(self, intent_id: str) -> dict:
        # TODO: settlement is confirmed via Paymob webhook (validate HMAC with
        #       PAYMOB_HMAC_SECRET). This method reconciles intent -> paid.
        raise NotImplementedError("Confirm via Paymob HMAC-validated webhook.")
