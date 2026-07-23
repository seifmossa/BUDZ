"""Flask application factory — the BUDZ experience layer.

Serves the JSON API (blueprints under /api), the customer PWA (frontend/)
and the owner dashboard (dashboard/) as static bundles so the whole thing
runs from a single Railway service.
"""
import os

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS

from backend.config import Config
from backend.db import init_db
from backend.routes.auth import auth_bp
from backend.routes.dashboard import dashboard_bp
from backend.routes.loyalty import loyalty_bp
from backend.routes.menu import menu_bp
from backend.routes.orders import orders_bp

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_FRONTEND = os.path.join(_ROOT, "frontend")
_DASHBOARD = os.path.join(_ROOT, "dashboard")


def create_app():
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)
    CORS(app)

    init_db()

    # On a fresh deploy the DB is empty; seed demo data so the dashboard/app aren't
    # blank. Idempotent (no-op once data exists) and never fatal to boot.
    if Config.SEED_ON_BOOT:
        try:
            from backend import seed
            if seed.ensure_seed():
                app.logger.info("Seeded demo data on boot (DB was empty).")
        except Exception as exc:  # pragma: no cover - defensive
            app.logger.warning("Boot seed skipped: %s", exc)

    for bp in (menu_bp, auth_bp, orders_bp, loyalty_bp, dashboard_bp):
        app.register_blueprint(bp, url_prefix="/api")

    @app.get("/api/health")
    def health():
        return jsonify({"ok": True, "use_mock": Config.USE_MOCK})

    # --- Static: customer PWA (root) ---
    @app.get("/")
    def index():
        return send_from_directory(_FRONTEND, "index.html")

    @app.get("/<path:path>")
    def frontend_static(path):
        full = os.path.join(_FRONTEND, path)
        if os.path.isfile(full):
            return send_from_directory(_FRONTEND, path)
        # SPA fallback
        return send_from_directory(_FRONTEND, "index.html")

    # --- Static: owner dashboard ---
    @app.get("/dashboard/")
    @app.get("/dashboard")
    def dashboard_index():
        return send_from_directory(_DASHBOARD, "index.html")

    @app.get("/dashboard/<path:path>")
    def dashboard_static(path):
        return send_from_directory(_DASHBOARD, path)

    return app


if __name__ == "__main__":
    create_app().run(debug=True, port=int(os.environ.get("PORT", 5000)))
