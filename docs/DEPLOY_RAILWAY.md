# Deploy BUDZ to a live URL (Railway)

Get a shareable `https://…` link with **zero database setup**. No command line — everything is
in the Railway web UI. Takes ~5 minutes.

> The app runs on mock Foodics/Paymob data (`USE_MOCK=true`) and auto-seeds demo users +
> orders on first boot, so the customer app and owner dashboard work immediately.

---

## Steps

### 1. Create the project from GitHub
1. Go to **[railway.app](https://railway.app)** and sign in (use "Login with GitHub").
2. Click **New Project → Deploy from GitHub repo**.
3. Authorize Railway to access your GitHub if prompted, then pick **`seifmossa/BUDZ`**.

### 2. Point it at the right branch
The work lives on a feature branch, not `main`.
1. Open the service → **Settings → Source** (or "Service Settings").
2. Set **Branch** to **`claude/budz-app-strategy-qxroxs`**.
3. Railway redeploys automatically.

Railway auto-detects Python (Nixpacks). It will:
- **Build:** `pip install -r backend/requirements.txt`
- **Start:** `gunicorn "backend.app:create_app()" --bind 0.0.0.0:$PORT` (from `railway.json` /
  `Procfile`)

No build/start configuration needed — it's already in the repo.

### 3. Add one variable
1. Open the service → **Variables**.
2. Add **`SECRET_KEY`** = any long random string (e.g. mash the keyboard).
3. Leave the rest — `USE_MOCK` defaults `true`, `SEED_ON_BOOT` defaults `true`, and
   `DATABASE_URL` stays **unset** on purpose (that selects zero-config SQLite).

### 4. Get your URL
1. Open the service → **Settings → Networking**.
2. Click **Generate Domain**.
3. Open the generated `https://…up.railway.app` link.

### 5. Verify
- **`/`** — the customer app (dayparted home, live menu).
- **`/dashboard`** — the owner dashboard (charts populated with demo data).
- **`/api/health`** — should return `{"ok": true, "use_mock": true}`.

Share the base URL — it works on phones too (it's an installable PWA: "Add to Home Screen").

---

## Good to know

**Data resets on redeploy.** Zero-config mode uses SQLite on Railway's ephemeral disk, so a
redeploy or restart wipes the DB — but the app **re-seeds demo data automatically** on the next
boot, so it's never empty. Perfect for a demo/pitch.

**Want data to persist? Add Postgres (optional, ~1 click):**
1. In the project, click **New → Database → Add PostgreSQL**.
2. Railway automatically injects a **`DATABASE_URL`** into your service.
3. Redeploy. The app detects `DATABASE_URL` and uses Postgres — **no code change**
   (`backend/config.py` rewrites the URL scheme for you). It seeds once, then persists.

**Going live with real Foodics/Paymob later:** set `USE_MOCK=false` and add the credentials
from [`04_Integration_Runbook.md`](04_Integration_Runbook.md), then implement the documented
adapter methods. The live adapters fail loudly until credentials exist, so misconfiguration is
obvious.

**Turn off demo seeding:** once you have real data, set `SEED_ON_BOOT=false`.
