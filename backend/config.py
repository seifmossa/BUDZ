"""Central configuration, driven entirely by environment variables.

The one switch that matters for this skeleton is ``USE_MOCK``: it selects
between the mock Foodics/Paymob adapters (seeded data, no network) and the
live adapter stubs (which require real credentials). Everything downstream
depends only on the adapter interface in ``adapters/base.py`` — see
``docs/04_Integration_Runbook.md`` for the swap procedure.
"""
import os
from dotenv import load_dotenv

load_dotenv()


def _as_bool(value: str, default: bool = True) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")

    # Database — Postgres in prod (Railway sets DATABASE_URL), SQLite in dev.
    _db_url = os.environ.get("DATABASE_URL")
    if _db_url and _db_url.startswith("postgres://"):
        # SQLAlchemy 2.x wants the driver-qualified scheme.
        _db_url = _db_url.replace("postgres://", "postgresql+psycopg://", 1)
    SQLALCHEMY_DATABASE_URI = _db_url or "sqlite:///budz.db"

    # Adapter selection
    USE_MOCK = _as_bool(os.environ.get("USE_MOCK"), default=True)

    # Seed demo data on boot when the DB is empty (so a fresh deploy isn't blank).
    SEED_ON_BOOT = _as_bool(os.environ.get("SEED_ON_BOOT"), default=True)

    # Foodics
    FOODICS_BASE_URL = os.environ.get("FOODICS_BASE_URL", "https://api-sandbox.foodics.com/v5")
    FOODICS_API_TOKEN = os.environ.get("FOODICS_API_TOKEN", "")
    FOODICS_BRANCH_ID = os.environ.get("FOODICS_BRANCH_ID", "")

    # Paymob
    PAYMOB_BASE_URL = os.environ.get("PAYMOB_BASE_URL", "https://accept.paymob.com/api")
    PAYMOB_API_KEY = os.environ.get("PAYMOB_API_KEY", "")
    PAYMOB_INTEGRATION_ID_CARD = os.environ.get("PAYMOB_INTEGRATION_ID_CARD", "")
    PAYMOB_INTEGRATION_ID_WALLET = os.environ.get("PAYMOB_INTEGRATION_ID_WALLET", "")
    PAYMOB_HMAC_SECRET = os.environ.get("PAYMOB_HMAC_SECRET", "")

    # Loyalty economics (confirm with owner — see docs/05)
    POINTS_PER_EGP = float(os.environ.get("POINTS_PER_EGP", "1"))
    POINTS_REDEEM_VALUE = float(os.environ.get("POINTS_REDEEM_VALUE", "0.05"))
