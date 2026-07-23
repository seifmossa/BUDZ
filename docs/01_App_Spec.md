# BUDZ — Customer App Spec

PWA-first (installable, fast), bilingual **EN/AR with full RTL**, currency **EGP**, phone-OTP
login. Built on **Drinkit principles**: the app is the default order channel, ruthless on
speed, personalization, and habit. Foodics is the source of truth for menu/orders/inventory/
loyalty; Postgres holds only BUDZ-specific data.

---

## 1. Screen list

### MVP (Phase 1)
| # | Screen | Purpose |
|---|--------|---------|
| 1 | **Home (dayparted)** | Coffee-forward AM / pizza-forward PM; "Your usual" one-tap reorder; featured. |
| 2 | **Menu** | Category tabs, item cards, tags, sold-out (86) state — synced from Foodics. |
| 3 | **Item customization** | Size, milk/alt, add-flavors (+30/+35/+40), crust, extras. |
| 4 | **Cart** | Line edits, running total, upsell slot. |
| 5 | **Checkout** | Pickup/delivery, address book, Paymob (card/wallet/InstaPay) + cash, points redeem. |
| 6 | **Order status** | Live: received → making → ready → completed. Hero of the AM rush. |
| 7 | **Account / OTP** | Phone-OTP login, profile, history, favorites. |
| 8 | **Loyalty wallet** | Points balance + value, earn/burn preview, tier. |

### V2 (Phase 2 — designed here, deferred in code)
| # | Screen | Purpose |
|---|--------|---------|
| 9 | **BUDZ Pass** | Coffee/Matcha subscription: fixed monthly fee for N drinks; quota tracker. |
| 10 | **Tiers** | Bud → Regular → VIP; perks and progress. |
| 11 | **Referrals** | Shareable code, reward state, "you both earn". |
| 12 | **Offers inbox** | Personalized: slow-hour nudge, birthday, win-back, cross-daypart unlock. |
| 13 | **Content / reels** | In-app IG/TikTok-style content to drive habit + discovery. |

---

## 2. Key flows

### Order-ahead + pickup (hero flow, target < 20s repeat)
```
Home → "Your usual" card → one-tap reorder → (cached payment) → Placed
     → Order status (received → making → ready) → pickup
```
First-time path: Home/Menu → item → customize → cart → checkout (choose pickup, pay) → status.

### Fast customization
Modifiers come from Foodics (single-select e.g. milk/crust, multi-select e.g. flavors/extras).
Live price updates as options are toggled. Milk alternatives: coconut/oat/almond/soy/
lactose-free (+15–20). Flavors +30/+35/+40. Crust: Neapolitan / gluten-free (+40).

### Delivery
Same cart; choose delivery → pick/add address (address book, Maadi zones) → fee by zone
`[GAP: zones/fees]` → Paymob → status.

### Payments
Paymob (cards; Vodafone/Orange/Etisalat Cash wallets; InstaPay) + **cash-on-pickup**. Foodics
has a native Paymob link. Electronic payment is created + confirmed via the payment adapter;
cash orders are created unpaid and settled at pickup.

### Loyalty (points)
Earn per EGP on the amount paid; **burn steered to high-margin items** (coffee/matcha/bakery)
in the UI. Wallet shows balance + EGP value. Redemption applied at checkout.

### Cross-daypart mechanic (V2)
Buy an AM coffee → unlock a PM pizza perk. Tracked per user (`am_orders`, `pm_orders`,
`cross_daypart_unlocked`); surfaced as an offer. This is the loop that fuses the two engines.

---

## 3. Data model (Postgres — BUDZ-only)

Foodics stays the source of truth for menu, orders, inventory and loyalty transactions.
Postgres stores the layer Foodics doesn't. Implemented in `backend/models.py`.

| Table | Key fields | Notes |
|-------|-----------|-------|
| `users` | phone, name, locale, tier, points_balance, referral_code | OTP identity + loyalty state. |
| `addresses` | user_id, label, line, area, is_default | Delivery address book. |
| `orders_meta` | user_id, **foodics_order_id**, channel, fulfilment, daypart, total, points_earned/redeemed, payment_method | Attribution for an order that lives in Foodics. |
| `subscriptions` | user_id, plan, drinks_quota, drinks_used, period, status | BUDZ Pass (V2). |
| `referrals` | referrer_id, referee_phone, reward_state | Referral tracking (V2). |
| `gamification` | user_id, streak_days, am_orders, pm_orders, cross_daypart_unlocked, badges | Habit-loop state. |
| `offers` | user_id, kind, title, body, active, redeemed, expires_at | Targeted offers (V2). |
| `content` | kind, title, media_url, link, active | In-app content/reels (V2). |
| `otp_codes` | phone, code, created_at | Dev OTP store; prod uses SMS provider. |

---

## 4. Foodics integration points

The app depends only on the adapter interface in `backend/adapters/base.py`. Concrete methods
map to Foodics v5 as follows (full detail in [`04_Integration_Runbook.md`](04_Integration_Runbook.md)).

| App need | Adapter method | Foodics endpoint (v5) | Direction |
|----------|----------------|-----------------------|-----------|
| Menu + modifiers | `get_menu()` | `GET /products?include=category,modifiers,modifiers.options` | Foodics → app |
| 86 / availability | `get_inventory()` | `GET /inventory_items` (or product availability) | Foodics → app |
| Place order | `create_order()` | `POST /orders` (branch, products, modifiers, type, payments) | **app → Foodics** |
| Live status | `get_order_status()` | `GET /orders/{id}` | Foodics → app |
| Loyalty | (Phase 1: BUDZ points; later reconcile) | Foodics CRM/loyalty | both |
| Payments | `create_intent()` / `confirm()` | Paymob Accept (native Foodics link available) | app ↔ Paymob |

**Why push orders into Foodics:** the kitchen display, inventory depletion (recipe/BOM), and
all reporting already run off Foodics. App orders must land there so BUDZ never runs two
disconnected order streams.

---

## 5. Brand system (implemented in `frontend/css/tokens.css`)

Coral `#E86A4F` + warm cream `#F9EAE4` + near-black `#1B1B1B`; big rounded corners, chunky
pill buttons, photography/emoji-forward cards, playful microcopy. Wordmark: bubbly rounded
"BU**DZ**". `[GAP: confirm exact hex / fonts / logo — using Poppins + Cairo (AR) as stand-ins.]`

---

## 6. What's built vs deferred in this repo

- **Built & runnable:** dayparted home, live menu + customization, cart, mock checkout
  (pickup/delivery + all payment methods), live order status, OTP account, loyalty wallet,
  EN/AR + RTL scaffold.
- **Deferred (designed above):** Pass subscription logic, tiers engine, referral rewards,
  personalized-offer targeting, content feed, full AR translation. These are Phase-2 buildout
  on the same adapter + data model.
