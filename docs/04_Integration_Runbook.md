# BUDZ — Foodics & Paymob Integration Runbook

The "mock now, real later" swap guide. The app depends **only** on the adapter interfaces in
`backend/adapters/base.py`. Going live means implementing the live adapter stubs and flipping
one env var — **no other app code changes**.

---

## 0. The switch

```bash
# .env
USE_MOCK=false            # selects the live adapters via backend/adapters/__init__.py
FOODICS_API_TOKEN=...     # required, or LiveFoodicsAdapter raises loudly on boot
PAYMOB_API_KEY=...        # required, or LivePaymentAdapter raises loudly on boot
```

`backend/adapters/__init__.py` is the only factory. Mock and live implementations both honor
the same ABCs, so routes never change.

---

## 1. Foodics (source of truth: menu, orders, inventory, loyalty)

**API:** Foodics v5, REST + Bearer token. Base URLs:
- Sandbox: `https://api-sandbox.foodics.com/v5`
- Prod: `https://api.foodics.com/v5`

**Auth:** create an app in the Foodics Console → obtain an API token with scopes for products,
orders, inventory, and CRM/loyalty. Send `Authorization: Bearer <token>`.

Implement these in `backend/adapters/foodics_live.py`:

| Method | Endpoint | Mapping notes |
|--------|----------|---------------|
| `get_menu()` | `GET /products?include=category,modifiers,modifiers.options` (paginate) | Map to app shape: `category`, `category_ar`, per-item `id/name_en/name_ar/price/image/tags/modifiers`. Attach `daypart` from category tags/config (Foodics has no native daypart → store in a BUDZ mapping table). |
| `get_inventory()` | `GET /inventory_items` (or product `is_active`/stock) | Return `{product_id: available_bool}` for auto-86. |
| `create_order()` | `POST /orders` | Body: `branch_id`, `type` (pickup/delivery), `products[]` (with `modifiers[]`), `customer`, `payments[]`. Return `foodics_order_id`. **This keeps kitchen + reporting unified.** |
| `get_order_status()` | `GET /orders/{id}` | Map Foodics status → `received | making | ready | completed`. |

**Loyalty:** Phase 1 runs BUDZ points in Postgres for control/speed. If BUDZ wants a single
loyalty ledger, reconcile with Foodics CRM/loyalty in Phase 2 (award/redeem via Foodics
customer endpoints). Document which system is authoritative before enabling both.

**Webhooks (recommended):** subscribe to Foodics order webhooks to push live status to the app
(instead of polling `get_order_status`). Validate signatures; update `orders_meta`.

**Rate limits & pagination:** respect Foodics pagination (`?page=`) and rate limits; cache the
menu in the experience layer with a short TTL + webhook-based invalidation.

---

## 2. Paymob (cards, wallets, InstaPay)

**API:** Paymob Accept. Base: `https://accept.paymob.com/api`. Foodics also offers a **native
Paymob link** — prefer it where it reduces PCI scope.

Implement these in `backend/adapters/paymob_live.py`:

| Method | Flow |
|--------|------|
| `create_intent(amount, method, meta)` | 1) `POST /auth/tokens` → auth token. 2) `POST /ecommerce/orders` (`amount_cents`) → order id. 3) `POST /acceptance/payment_keys` with the right `integration_id` (card vs wallet) → `payment_key`. 4) Build hosted checkout iframe URL (card) or wallet redirect (Vodafone/Orange/Etisalat Cash) / InstaPay. Return `{intent_id, status, checkout_url}`. |
| `confirm(intent_id)` | Settlement is confirmed by **Paymob webhook**, not a client call. Validate the callback **HMAC** with `PAYMOB_HMAC_SECRET`; on success mark the intent paid and the order paid. |

**Amounts:** Paymob works in **cents** — multiply EGP by 100.

**Cash-on-pickup:** never touches Paymob. Order is created in Foodics as unpaid; settled at the
counter (Foodics records the cash payment).

**Webhook endpoint (to add in Phase 1):** `POST /api/payments/paymob/callback` — verify HMAC,
reconcile `intent_id` → `orders_meta`, and finalize the order. Handle idempotency (Paymob may
retry).

**Refunds:** `POST /acceptance/void_refund/refund` with the transaction id; reflect in Foodics.

---

## 3. Security checklist before go-live

- [ ] Secrets only in Railway env vars / `.env` (never committed). `.env.example` documents
      names only.
- [ ] Paymob callback **HMAC validated**; reject unsigned/replayed callbacks (idempotency key).
- [ ] Foodics webhook signatures validated.
- [ ] OTP: move from dev echo to a real SMS provider; rate-limit `request-otp` per phone/IP;
      expire codes; never return the code in prod.
- [ ] HTTPS enforced (Railway provides TLS); CORS locked to the app origin.
- [ ] PII (phone, addresses) access-controlled; align retention with local norms.

---

## 4. Test plan for the swap

1. Foodics sandbox: `get_menu()` returns real products; app renders them.
2. Place an order in-app → confirm it appears in Foodics (kitchen/orders) with correct
   modifiers and totals.
3. `get_order_status()` reflects Foodics status changes (or webhook pushes them).
4. Paymob sandbox: card + wallet + InstaPay each reach a paid state via callback; cash order
   stays unpaid until counter settlement.
5. Points earn/burn reconciles; dashboard KPIs populate from live `orders_meta`.
6. Only after all green in sandbox: switch base URLs + prod credentials.
