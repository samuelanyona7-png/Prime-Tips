# PRIME TIPS EMPIRE — integrated separate product access (build 1)

This package is an additive update to the supplied PRIME TIPS EMPIRE `main.py`.
It preserves the existing football bot, Telegram album reaction logic, existing
website accounts, current Football VIP entitlements, and PayHero callback route.

## Product separation

- `football_vip` continues using the existing `web_entitlements` / `subscriptions` logic.
- `prime_fx_pro` uses `product_entitlements` and `product_orders`.
- `prime_deriv` uses `product_entitlements` and `product_orders`.

The two trading divisions do not share subscription expiry or payment records with
Football VIP or with each other. A single existing website account can have
independent entitlements for both trading divisions.

## New API routes

All routes require the existing website authentication (`Authorization: Bearer <Firebase ID token>`
or the existing signed website session cookie).

- `GET /api/products/catalog` — lists PRIME FX PRO and PRIME DERIV, demo availability,
  configured live price, and the signed-in user's live entitlement.
- `GET /api/products/access` — returns independent demo/live access states.
- `POST /api/products/checkout` — body: `{"product":"prime_fx_pro","phone":"07XXXXXXXX"}` or
  `{"product":"prime_deriv","phone":"07XXXXXXXX"}`. It uses the existing PayHero setup.
- `POST /api/products/order-status` — body: `{"reference":"..."}`.

## Configure prices before enabling live subscriptions

The default price is 0, which deliberately disables checkout. Set these environment
variables in the existing Render service only after deciding your prices:

- `PRIME_FX_PRO_MONTHLY_PRICE_KES`
- `PRIME_FX_PRO_SUBSCRIPTION_DAYS` (default 30)
- `PRIME_DERIV_MONTHLY_PRICE_KES`
- `PRIME_DERIV_SUBSCRIPTION_DAYS` (default 30)

Do not replace your existing environment variables. Keep all PayHero, Telegram,
Firebase, and database secrets in Render environment settings, never in source files.

## Important scope boundary

This build adds separate account entitlements and verified PayHero subscription
activation. The API advertises demo availability, but it does **not** implement
the demo trading engine, demo limits, or real market chart UI. It does not connect
to MT5, execute live Forex/Deriv trades, or authenticate to Deriv. No broker
passwords or API tokens should be collected by the website. Demo trading and live
execution must remain distinct. Live execution requires a separate, tested
integration and appropriate compliance review.

## Deployment caution

Do not overwrite your live Render service until you have a database backup and have
tested this package in a separate staging service using a copy of your database.
The `init_db()` migration only creates the new product tables; it does not drop or
rewrite existing tables.
