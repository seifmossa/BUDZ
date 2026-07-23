# BUDZ — Executive Summary

**BUDZ** is a premium, social-first pizzeria + specialty-coffee house in Degla, Maadi
(Cairo). Two revenue engines run off one kitchen: **specialty coffee & matcha** (mornings +
all-day) and **Neapolitan pizza** (evenings). The audience is young, affluent, expat-heavy,
Instagram/TikTok-native (`@budzegypt`). BUDZ already runs on **Foodics** (POS, inventory,
recipes, CRM/loyalty, reporting, Talabat/elmenus integration, Paymob).

## The thesis

Today, discovery and a growing share of orders leak through aggregators (Talabat/elmenus),
which take a large margin cut and — more importantly — **own the customer relationship and the
data**. Drinkit (Dodo Brands) proved the counter-move: make **your own app the default way to
order**, and win on speed, personalization, and habit. BUDZ has the two ingredients that make
this work in Egypt — a **high-frequency beverage occasion** (daily coffee) and a
**high-ticket evening occasion** (pizza) — under one brand.

We build a **BUDZ experience layer on top of Foodics** (not a POS rebuild): a customer PWA +
owner dashboard that pushes every order back into Foodics so the kitchen and reporting stay
unified. On top of Foodics we add the layer it doesn't provide — habit mechanics: a Coffee/
Matcha **Pass** subscription, tiers, referrals, and a **cross-daypart loop** that turns a
morning coffee habit into evening pizza demand.

## What we're building (three deliverables)

1. **Customer app (PWA-first)** — order-ahead + pickup with live status (the AM-rush hero
   flow, repeat order in < 20s), dayparted home (coffee-forward AM, pizza-forward PM), fast
   customization, delivery, Paymob + cash, and a visible loyalty wallet. V2 adds the Pass,
   tiers, referrals, and personalized offers.
2. **Strategy** — take margin back from aggregators, raise beverage frequency, lift average
   ticket via bundles, monetize habit via subscription + retail beans, and compound an
   **owned-data + habit-loop moat**.
3. **Execution plan** — Phase 0 Foundations → Phase 1 MVP → Phase 2 Habit loop → Phase 3
   Scale, each with milestones, owners, KPIs, and an IG/TikTok-led launch.

## The growth path

**Nail one venue's unit economics → systematize it on Foodics → multiply / franchise.** Every
process becomes software (menu, loyalty, subscription, dashboard config), so the second and
tenth branch inherit the first's playbook.

## KPIs we run on

Owned-channel order share · orders/user (frequency) · avg ticket · AM→PM cross rate ·
loyalty redemption · active subscriptions · COGS% · labor% · waste% · **app-vs-Talabat
margin per order**.

## Status of this repository

A **runnable skeleton** proves the architecture end-to-end today: a BUDZ-branded PWA (dayparted
home, live menu, cart, mock checkout, live order status, OTP account, loyalty wallet), a Flask
API with a **Foodics/Paymob adapter seam** (mock now, live stubs with endpoint TODOs), and a
Chart.js owner dashboard on seeded data. Deep V2 features are **designed in these docs and
deferred in code**. Going live is flipping `USE_MOCK=false` and implementing the documented
adapter methods — no rework of the app. Assumptions and missing inputs are tracked in
[`05_Open_Questions_GAPs.md`](05_Open_Questions_GAPs.md).
