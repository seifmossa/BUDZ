# BUDZ — Business Strategy

> All figures below are **illustrative unit economics** built on stated assumptions. Replace
> the bracketed `[GAP]` inputs with real Foodics/Paymob numbers to finalize. The *structure*
> of the argument holds regardless of the exact values.

---

## 1. Positioning

**BUDZ is Maadi's daily habit — premium coffee & matcha by day, Neapolitan pizza by night —
ordered fastest through its own app.**

- Not "a café that also does pizza," but **one brand with two high-margin occasions** sharing a
  kitchen, a loyalty wallet, and a customer relationship.
- Premium but playful: coral/cream, cheeky microcopy, IG/TikTok-native (`@budzegypt`).
- Against aggregators (Talabat/elmenus), BUDZ competes on **speed + habit + price-to-loyal-
  customer**, not on being one more logo in a delivery grid.

---

## 2. Profit thesis — five levers

### Lever 1 — Take margin back from aggregators
Aggregator commissions in Egypt run roughly **`[GAP: 20–30%]`** of order value. Every order
migrated from Talabat/elmenus to the BUDZ app converts that commission into retained margin
(minus ~`[GAP: 2–3%]` Paymob processing).

*Illustrative, per EGP 130 beverage order:*
| Channel | Commission/fees | BUDZ keeps |
|---------|-----------------|-----------|
| Talabat/elmenus (25%) | −EGP 32.5 | EGP 97.5 |
| BUDZ app (card, 2.5%) | −EGP 3.3 | **EGP 126.7** |
| BUDZ app (cash) | −EGP 0 | **EGP 130** |

→ ~**EGP 29–32 more margin per order** on beverages simply by owning the channel. On pizza the
absolute gap is 3× larger.

### Lever 2 — Raise beverage frequency
Coffee is a **daily** occasion; that's the frequency engine. The app's job is to make the AM
repeat-order friction-free (< 20s "your usual"), and the Pass to pre-commit demand. Target:
lift **orders/user/month** on beverages via reorder + Pass + streaks.

### Lever 3 — Lift average ticket via bundles & cross-daypart
- AM bundles: coffee + croissant/cookie (bakery is high-margin).
- PM bundles: pizza + lemonade/dessert.
- **Cross-daypart loop:** an AM coffee unlocks a PM pizza perk — the single most valuable
  mechanic, because it converts a EGP 130 beverage customer into a EGP 400 pizza customer
  under the same login.

### Lever 4 — Cut waste & COGS
Foodics recipes/BOM already deplete inventory per sale. Use its reporting to (a) forecast prep
by daypart, (b) 86 low-stock items in-app automatically via `get_inventory()`, (c) track
**waste%** and **COGS%** as first-class KPIs. Milk-alt and matcha lines especially benefit from
tighter prep forecasting.

### Lever 5 — Add retail + subscription (new margin, no new kitchen load)
- **Retail beans** e-commerce/subscription (house blend, single origin) — high margin, ships
  the brand home, near-zero marginal labor.
- **BUDZ Pass** — recurring pre-paid revenue + a daily reason to open the app (see §4).

---

## 3. Loyalty economics (points)

- **Earn:** `POINTS_PER_EGP` (default **1 pt / EGP**) on amount paid.
- **Burn:** `POINTS_REDEEM_VALUE` (default **EGP 0.05 / pt**) → a ~5% effective reward rate,
  steered toward **high-margin redemptions** (coffee/matcha/bakery) so the cost of the reward
  lands on the cheapest-to-serve items. `[GAP: confirm ratio with owner.]`
- Points are visible in the wallet at all times (habit reinforcement). Redemption is a KPI:
  high redemption = engaged base; runaway redemption on low-margin items = leak to fix.

---

## 4. Subscription economics — the BUDZ Pass

**Model:** fixed monthly fee for up to *N* drinks (Drinkit-style). The math works because of
**(a) low beverage COGS, (b) breakage, and (c) attachment sales** on every visit.

*Illustrative Coffee Pass — assumptions clearly stated:*
| Input | Assumption |
|-------|-----------|
| Price | **EGP 1,499 / month** `[GAP]` |
| Quota | up to 30 drinks (≈1/day) |
| Realized redemption | **20 drinks/month** (breakage on the other 10) |
| Drink COGS | **EGP 25** (beans, milk, cup) `[GAP]` |
| Attachment | 1 in 3 visits adds a pastry (EGP 90, ~65% margin) |

**Per subscriber / month:**
- Beverage COGS: 20 × 25 = **EGP 500**
- Beverage contribution: 1,499 − 500 = **EGP 999**
- Attachment: ~7 pastries × EGP 90 × 65% ≈ **EGP 410**
- **Total contribution ≈ EGP 1,400 / subscriber / month**, plus **20 app opens** and a
  near-locked daily habit.

Even at heavier redemption (25 drinks), contribution stays strongly positive; the Pass mainly
**buys frequency and lock-in**, and every visit is a cross-sell surface (bakery now, pizza via
the cross-daypart loop). Retention > headline margin is the point.

---

## 5. Growth path

**Nail one venue → systematize on Foodics → multiply / franchise.**

1. **Prove Degla's unit economics** on owned channel: hit target owned-share, frequency, avg
   ticket, and Pass attach. Get the dashboard KPIs green.
2. **Systematize:** menu, modifiers, loyalty rules, Pass config, offers, and the dashboard all
   live as config on top of Foodics — the operating model *is* software.
3. **Multiply / franchise:** a new branch inherits the Foodics setup + the BUDZ experience
   layer + the playbook. Franchisees run the same app; BUDZ keeps the data and brand.

---

## 6. Moats

- **Brand** — a distinctive, IG/TikTok-native identity in an affluent, high-density catchment.
- **Owned data + habit loop** — every app order, Pass, streak, and cross-daypart unlock is
  first-party data aggregators never see. Personalization compounds; switching cost grows with
  points, tier, and Pass.
- **Ops-as-software** — recipes/BOM, loyalty, subscription, and reporting encoded on Foodics +
  the experience layer, so quality and economics replicate across branches.

---

## 7. KPIs — the dashboard we run on

Implemented in `backend/routes/dashboard.py` and visualized in `dashboard/`.

| KPI | Definition | Why it matters |
|-----|-----------|----------------|
| **Owned-channel order share** | app orders ÷ all orders | The core margin migration. |
| **Orders / user (frequency)** | orders ÷ active users | Habit strength. |
| **Avg ticket (EGP)** | revenue ÷ orders | Bundling/upsell effectiveness. |
| **AM→PM cross rate** | users active in both dayparts ÷ active users | The two-engine fusion. |
| **Loyalty redemption rate** | orders using points ÷ orders | Engagement (and leak watch). |
| **Active subscriptions** | active Passes | Recurring revenue + lock-in. |
| **COGS %** | COGS ÷ revenue (from Foodics) | Margin discipline. |
| **Labor %** | labor ÷ revenue | Ops efficiency. |
| **Waste %** | waste ÷ ingredient cost (Foodics) | Prep forecasting. |
| **App-vs-Talabat margin/order** | retained margin delta per order | The whole thesis, in one number. |

Targets per phase are in [`03_Phased_Plan.md`](03_Phased_Plan.md).
