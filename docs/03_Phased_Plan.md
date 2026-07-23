# BUDZ — Phased Execution Plan

Four phases from foundations to scale. Timelines are **rough estimates** for a small team
(1 full-stack dev, 1 owner/ops lead, part-time design/marketing) `[GAP: confirm team]`. Owners
are role labels, not names.

Legend — Owners: **ENG** (engineering), **OPS** (owner/operations), **MKT** (marketing/
social), **DSGN** (design).

---

## Phase 0 — Foundations  ·  ~2 weeks

**Goal:** everything needed to build safely on Foodics.

| Milestone | Owner | Detail |
|-----------|-------|--------|
| Foodics API access + app | OPS/ENG | Create Foodics app, get token/scopes, sandbox first. |
| Menu sync | ENG | Map Foodics `/products` + modifiers → app menu shape. Replace seed. |
| Paymob setup | OPS/ENG | Keys, integration IDs (card/wallet), HMAC; use Foodics-native link. |
| Repo + Railway skeleton | ENG | ✅ **done** (this repo): Flask + PWA + dashboard + adapter seam. |
| Brand design tokens | DSGN | ✅ **scaffolded** — confirm exact hex/fonts/logo (`[GAP]`). |
| Foodics audit | OPS | Recipes/BOM complete, loyalty ON, reporting/labor tracking on. |

**Success criteria:** `USE_MOCK=false` returns a real menu from Foodics sandbox; a test order
posts to Foodics; a test payment clears in Paymob sandbox.

---

## Phase 1 — MVP app  ·  ~4–6 weeks

**Goal:** the app becomes a real, orderable channel that feeds Foodics.

| Milestone | Owner | Detail |
|-----------|-------|--------|
| Menu + dayparted home | ENG | ✅ scaffolded — wire to live Foodics menu. |
| Order-ahead + pickup + live status | ENG | Hero flow; real Foodics status mapping. |
| Delivery + address book | ENG | Maadi zones/fees (`[GAP]`). |
| Payments live | ENG | Paymob card/wallet/InstaPay + cash-on-pickup. |
| Basic points | ENG | Earn/burn; orders push into Foodics. |
| Owner dashboard v1 | ENG | ✅ scaffolded — connect to live order data. |
| Soft launch to staff + regulars | OPS/MKT | Closed test, gather friction data. |

**Success criteria & KPI targets:**
- ≥ **`[GAP: 40%]` owned-channel order share** within 60 days of launch.
- AM repeat order (returning user) completes in **< 20s**.
- Order-push-to-Foodics success rate **> 99%**.
- Crash-free / order-failure rate **< 1%**.

---

## Phase 2 — Habit loop  ·  ~6–8 weeks

**Goal:** convert usage into habit and recurring revenue.

| Milestone | Owner | Detail |
|-----------|-------|--------|
| BUDZ Coffee/Matcha Pass | ENG/OPS | Subscription billing (Paymob recurring), quota tracker. |
| Tiers (Bud → Regular → VIP) | ENG | Thresholds + perks; surfaced on account. |
| Referrals | ENG/MKT | Shareable code, dual-sided reward, fraud guard. |
| Personalized offers | ENG | Slow-hour nudge, birthday, win-back (targeting from owned data). |
| **Cross-daypart mechanic** | ENG | AM coffee → PM pizza perk; the two-engine fusion. |
| In-app content/reels | ENG/MKT | IG/TikTok content surfaced in-app. |

**Success criteria & KPI targets:**
- **`[GAP: 60%+]` owned-channel share.**
- **AM→PM cross rate ≥ `[GAP: 25%]`.**
- **`[GAP: N]` active Passes** and Pass 30-day retention **> 80%**.
- Frequency (orders/user/month) up **`[GAP: +30%]`** vs Phase 1.

---

## Phase 3 — Scale  ·  ongoing

**Goal:** turn one proven venue into a replicable system.

| Milestone | Owner | Detail |
|-----------|-------|--------|
| Retail beans e-commerce/subscription | ENG/OPS | House blend + single origin, ship-to-home. |
| Multi-branch config | ENG | Branch selector, per-branch menu/inventory/hours. |
| Franchise playbook tooling | OPS/ENG | Onboarding config, brand + ops standards as software. |

**Success criteria:** a second location launches on the same stack with no code changes —
only Foodics + config; retail becomes a standalone margin line.

---

## Launch & marketing plan (IG/TikTok-led)

BUDZ's existing social strength (`@budzegypt`) is the cheapest app-adoption channel.

1. **Pre-launch (Phase 1 end):** tease the app on IG/TikTok; "skip the line" AM-rush angle;
   waitlist for founding **Bud** perks.
2. **Launch week:** app-exclusive offer (e.g. first coffee bonus points); QR on cups, tables,
   receipts, and the storefront; staff prompt every walk-in to order next time in-app.
3. **Creator seeding:** Maadi micro-influencers post their "usual" reorder + Truffle Mushroom
   pizza; UGC via a branded reorder screen and referral codes.
4. **Habit push (Phase 2):** launch the **Pass** with a founding-member price; run the
   cross-daypart unlock as a content-native campaign ("your morning coffee just bought you
   pizza tonight"). Referrals amplify via shareable rewards.
5. **Always-on:** in-app content/reels + personalized offers keep the loop warm; slow-hour
   nudges smooth demand.

**Adoption KPIs:** app installs, install→first-order conversion, QR-attributed signups,
referral K-factor, share of walk-ins ordering in-app.

---

## Cross-phase dependency snapshot

```
Phase 0 (Foundations)
   └─> Phase 1 (MVP: order + pay + points + dashboard)
          └─> Phase 2 (Pass, tiers, referrals, cross-daypart)
                 └─> Phase 3 (retail, multi-branch, franchise)
```
Each phase must hit its success criteria before the next begins — this is the "nail one venue
first" discipline from the strategy.
