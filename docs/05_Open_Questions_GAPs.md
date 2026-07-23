# BUDZ — Open Questions & Assumptions (`[GAP]`s)

Everything the build assumed because a real input was missing. Confirm each with the owner;
most are one-line config changes, not rework. Grouped by area.

## Brand
- [ ] **Exact hex / fonts / logo.** Used coral `#E86A4F`, cream `#F9EAE4`, ink `#1B1B1B`;
      Poppins (Latin) + Cairo (Arabic) as stand-in fonts; text wordmark for "BUDZ".
      → Update `frontend/css/tokens.css` + `design/budz_pitch.html`.
- [ ] Real photography for menu items (currently emoji placeholders).

## Menu & pricing
- [ ] **Real menu export** from Foodics (~150 SKUs). Repo ships a ~40-item representative
      sample in `backend/data/menu_seed.json`.
- [ ] Confirm modifier prices (milk-alt +15–20, flavors +30/35/40, crust +40) and which items
      carry which modifier groups.
- [ ] **Daypart tagging** — Foodics has no native daypart. Confirm which categories are AM /
      PM / all-day (assumed: coffee & matcha all-day, breakfast AM, pizza PM).

## Loyalty & subscription economics
- [ ] **Points ratio** — assumed 1 pt/EGP earn, EGP 0.05/pt burn (~5%). Confirm.
- [ ] Which items are redemption-eligible (assumed high-margin: coffee/matcha/bakery).
- [ ] **BUDZ Pass** price, quota, and rules — assumed EGP 1,499/mo for ~30 drinks. Confirm.
- [ ] Tier thresholds and perks for Bud → Regular → VIP.
- [ ] Referral reward amounts (both sides) and anti-fraud rules.

## Operations & fulfilment
- [ ] **Delivery zones & fees** for Maadi (none modeled yet).
- [ ] Order prep-time estimates per daypart (for accurate "ready" ETAs).
- [ ] Whether loyalty should be authoritative in **BUDZ Postgres** or **Foodics CRM** (Phase 1
      assumes BUDZ points; reconcile in Phase 2).

## Integrations & infra
- [ ] Foodics **API token + scopes** and **branch_id** (sandbox first).
- [ ] Foodics order-status mapping to `received/making/ready/completed`.
- [ ] Paymob **API key, integration IDs** (card/wallet), **HMAC secret**; confirm use of the
      Foodics-native Paymob link vs direct Accept API.
- [ ] SMS provider for production OTP (dev currently echoes the code).
- [ ] Railway project + `DATABASE_URL` (Postgres) provisioning.

## Team & timeline
- [ ] Team composition and availability (plan assumes 1 dev + owner + part-time design/MKT).
- [ ] Per-phase KPI **targets** — the plan lists placeholder targets (e.g. 40% → 60% owned
      share); set real ones with the owner.

---

### Assumptions we proceeded on (so the build isn't blocked)
- App is PWA-first; native wrapper is a later step.
- Foodics is the source of truth; BUDZ Postgres stores only BUDZ-specific data.
- Mock adapters back the current build; live adapters are stubbed with exact endpoint TODOs.
- EN/AR + RTL is scaffolded; full Arabic copy is a Phase-1/2 content task.
