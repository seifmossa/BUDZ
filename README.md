# BUDZ — Drinkit-style Digital Ecosystem

A customer app + owner dashboard + strategy for **BUDZ**, a premium pizza + specialty-coffee
house in Degla, Maadi (Cairo). Built **on top of Foodics** (the existing POS/inventory/CRM/
loyalty), not a POS rebuild. The app is designed to be the **default way to order** — fast,
personalized, habit-forming (the Drinkit playbook).

This repo is **docs-first with a runnable skeleton**: the strategy + plan are the primary
deliverable, backed by a thin app that proves the architecture end-to-end.

---

## What's here

```
docs/         Strategy & plan (start here)
  00_Executive_Summary.md
  01_App_Spec.md              screens, flows, data model, Foodics integration points
  02_Strategy.md              positioning, profit thesis, subscription economics, KPIs
  03_Phased_Plan.md           Phase 0-3 milestones, owners, timeline, launch plan
  04_Integration_Runbook.md   Foodics + Paymob "mock now, real later" swap guide
  05_Open_Questions_GAPs.md   assumptions + inputs to confirm with the owner

backend/      Flask experience layer (API) + Foodics/Paymob adapter seam
frontend/     Customer PWA (vanilla JS, installable)
dashboard/    Owner dashboard (Chart.js, vendored)
design/       Shareable branded pitch page (source of the Artifact)
```

## Architecture

```
Customer PWA  +  Owner Dashboard
          │
          ▼
   BUDZ experience layer (Flask)  ── Postgres (BUDZ-only: users, subs, referrals,
          │                                       gamification, offers, content)
          ▼
   Foodics API  (source of truth: menu, orders, inventory, loyalty)
   Paymob       (cards, wallets, InstaPay)
```

The app talks only to **adapter interfaces** (`backend/adapters/base.py`). `USE_MOCK=true`
runs everything on seeded data with no external calls; `USE_MOCK=false` selects live adapter
stubs (implement the documented endpoints + add credentials — see the runbook). This seam is
the entire "mock now, real later" story.

## Run it locally

```bash
pip install -r backend/requirements.txt
python -m backend.seed          # seeds SQLite with demo users + orders
gunicorn "backend.app:create_app()" --bind 127.0.0.1:5000
# or: FLASK_APP="backend.app:create_app" flask run
```

Then open:
- **Customer app:** http://127.0.0.1:5000/
- **Owner dashboard:** http://127.0.0.1:5000/dashboard
- **API health:** http://127.0.0.1:5000/api/health

The dev OTP is returned in the login response (mock mode), so you can sign in without SMS.

## Deploy to a live URL (Railway)

Get a shareable `https://…` link with **zero database setup** — no CLI, all in the Railway web
UI. Full click-by-click walkthrough: **[`docs/DEPLOY_RAILWAY.md`](docs/DEPLOY_RAILWAY.md)**.

Short version: railway.app → **New Project → Deploy from GitHub repo** → `seifmossa/BUDZ` →
set branch to `claude/budz-app-strategy-qxroxs` → add a `SECRET_KEY` variable → **Generate
Domain**. Railway uses the included `Procfile` / `railway.json`
(`gunicorn "backend.app:create_app()" --bind 0.0.0.0:$PORT`) and pins Python via
`.python-version`. The app auto-seeds demo data on first boot (`SEED_ON_BOOT=true`), so the
dashboard is never blank. Add a Railway Postgres later for persistence — the app picks up
`DATABASE_URL` with no code change.

## Design workflow (Figma MCP)

The repo ships a project-scoped [`.mcp.json`](.mcp.json) that connects
[Claude Code](https://claude.com/claude-code) to Figma's official MCP server over HTTP
(`https://mcp.figma.com/mcp`) — the committed equivalent of:

```bash
claude mcp add --transport http figma https://mcp.figma.com/mcp
```

With this in place, Claude Code can read designs from Figma into code and push UI back into
Figma without any per-machine setup. On first use Claude Code prompts to approve the
project MCP server and to authenticate with Figma in the browser (OAuth — no token is stored
in the repo).

## Status

- **Built & runnable:** dayparted home, live menu + fast customization, cart, mock checkout
  (pickup/delivery + card/wallet/InstaPay/cash), live order status, phone-OTP account, loyalty
  wallet, EN/AR + RTL scaffold; owner dashboard with the strategy KPIs; adapter seam.
- **Designed in docs, deferred in code:** BUDZ Pass subscription, tiers, referrals engine,
  personalized offers, content feed, full Arabic copy — Phase-2 buildout on the same seam.

See [`docs/05_Open_Questions_GAPs.md`](docs/05_Open_Questions_GAPs.md) for assumptions and the
inputs needed to go live.
