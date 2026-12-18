# Week 22 · promotion-service

<div class="gp-banner" markdown>
**Coupons, deals, combos, and "buy 3, save more".** Growth marketing needs offers, and offers touch money,
so they get their own service with strict rules: every discount is allocated per line, every redemption is
capped, and nothing is ever discounted twice.
</div>

| | |
|---|---|
| **Type** | New domain service |
| **Service** | `promotion-service` |
| **Build** | Week 22 |
| **Owns** | promotions, coupon codes, eligibility rules, redemptions, budgets |
| **Database** | PostgreSQL `promotion` + Redis (redemption counters) |
| **Depends on** | pricing (calls promotion during a quote), checkout (reserve/commit redemptions), order (cancellations) |
| **Jira epic** | `SVC-promotion` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| ADM-013 | Coupon and promotion management | Given an admin, when they create a coupon with a code, rule, budget, and dates, then it is inactive until its start time and every change is audit-logged |
| CUS-078 | Apply a coupon; suggest the best coupon | Given a cart of ₹501 and coupon FLAT50 (₹50 off ≥ ₹499), when the customer applies it, then the quote shows −₹50 split across the lines; and the cart screen suggests the coupon that saves the most |
| CUS-066 | Tiered pricing ("buy 3, save more") | Given a "3 for ₹150" rule on a ₹55 SKU, when the cart has 3, then the quote shows ₹150 for the 3 and a hint "add 1 more to save" appears at 2 |
| CUS-065 | Combo packs and bundles | Given a bundle of bread + butter at ₹99, when both SKUs are in the cart, then the bundle price applies once per complete set and the saving is shown on the bill |
| CUS-032 | Deals of the day / offers zone | Given deals scheduled for today at the customer's store, when they open the offers zone, then only live, in-stock deals appear, sorted by saving, and they disappear at their end time |

## Data model

```sql title="promotion: V1__init.sql"
CREATE TABLE promotion (
  id UUID PRIMARY KEY, name TEXT NOT NULL,
  kind TEXT NOT NULL,                 -- COUPON, DEAL, TIERED, BUNDLE
  benefit JSONB NOT NULL,             -- {"type":"FLAT_OFF","amountPaise":5000} | PERCENT_OFF | FREE_DELIVERY | BUY_X_GET_Y
  rules JSONB NOT NULL,               -- min cart, SKUs/categories, stores, first order only, payment method
  funded_by TEXT NOT NULL DEFAULT 'PLATFORM',   -- PLATFORM or BRAND (brand-funded discounts are billed back)
  budget_paise BIGINT, max_redemptions INT, max_per_user INT NOT NULL DEFAULT 1,
  starts_at TIMESTAMPTZ NOT NULL, ends_at TIMESTAMPTZ NOT NULL,
  status TEXT NOT NULL DEFAULT 'DRAFT', version BIGINT NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(), updated_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE coupon_code (code TEXT PRIMARY KEY, promotion_id UUID NOT NULL REFERENCES promotion(id));
CREATE TABLE redemption (
  id UUID PRIMARY KEY, promotion_id UUID NOT NULL REFERENCES promotion(id), user_id UUID NOT NULL,
  checkout_id UUID UNIQUE NOT NULL, order_id UUID, discount_paise BIGINT NOT NULL,
  status TEXT NOT NULL,               -- RESERVED, COMMITTED, RELEASED
  created_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE INDEX ix_redemption_user ON redemption(promotion_id, user_id) WHERE status <> 'RELEASED';
-- plus the standard outbox_event table (see Database design → first Flyway migration)
```

## API

| Method & path | Caller | Purpose |
|---|---|---|
| `POST /internal/promotions/evaluate` | pricing | Given cart lines, store, user: return applicable benefits, allocated per line |
| `GET /api/v1/offers?storeId=` | apps | Deals of the day and the offers zone |
| `GET /api/v1/coupons/suggest` | apps | Best coupons for the current cart |
| `POST /internal/redemptions` · `/{id}/commit` · `/{id}/release` | checkout | Reserve → commit → release, like stock |
| `CRUD /api/v1/admin/promotions` | admin console | Create, schedule, pause, report |

## Events

| Direction | Event | Why |
|---|---|---|
| Publishes | `promotion.promotion.activated` / `ended` | Search and home rails show deal badges |
| Publishes | `promotion.redemption.committed` | Analytics; brand-funded billing |
| Consumes | `order.order.cancelled` | Release the redemption so the user can use the coupon again |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### Schema & benefit model
- Copy `service-template` to `promotion-service`; add the migration above.
- Model benefits as a sealed interface: `FlatOff`, `PercentOff` (with cap), `FreeDelivery`, `BuyXGetY`, `TieredPrice`, `BundlePrice`.
- Write the per-line allocation rule and unit tests for every benefit type.

<div class="gp-done" markdown>**Done when:** unit tests show every benefit allocates to lines in paise, and the line shares always sum to the total discount.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Admin management
- Admin CRUD with validation (end after start, budget ≥ 0, codes unique, case-insensitive).
- Scheduler activates and ends promotions on time; publish `promotion.promotion.activated` / `ended` via the outbox.
- Audit log for every change (who, what, before, after).

**Features:** ADM-013

<div class="gp-done" markdown>**Done when:** a coupon created for tomorrow is invisible today and goes live at its start time without anyone pressing a button.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Evaluate, coupons & best-coupon suggestion
- `POST /internal/promotions/evaluate`: eligibility (min cart, store, first order, user limit), then benefits, then allocation.
- Pricing calls it while building a quote; the quote shows the discount per line.
- Suggest: evaluate every coupon the user may use against the cart and return the top 3 by saving.

**Features:** CUS-078

<div class="gp-done" markdown>**Done when:** the Priya example (₹501 cart, FLAT50) quotes ₹451 with shares ₹10.78 / ₹24.45 / ₹4.89 / ₹9.88.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Tiered prices, bundles & deals
- Tiered and bundle benefits in evaluate, with an "add N more to save" hint.
- `GET /offers` for the offers zone: live, in-stock deals at the store, sorted by saving.
- Angular admin screens; Flutter offers zone and coupon sheet behind the `promotions` flag.

**Features:** CUS-066, CUS-065, CUS-032

<div class="gp-done" markdown>**Done when:** "3 for ₹150" and a bread + butter bundle both price correctly in a contract test with pricing.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Redemptions in checkout & release
- Checkout gets a new saga step, RESERVE_PROMOTION, after PRICE: reserve, commit on order, release on failure.
- Budget and per-user caps checked atomically (row lock or a Redis counter with a DB backstop).
- Consume `order.order.cancelled` to release; staging E2E; production with the flag on for 10%.

<div class="gp-done" markdown>**Done when:** 100 parallel checkouts with a 10-use coupon produce exactly 10 committed redemptions.</div>
</div>

## Key code

```java title="domain/Allocation.java"
/** Split a discount across lines in proportion to line value; the last line takes the rounding remainder. */
static List<Long> allocate(long discountPaise, List<Long> linePaise) {
    long total = linePaise.stream().mapToLong(Long::longValue).sum();
    var shares = new ArrayList<Long>();
    long given = 0;
    for (int i = 0; i < linePaise.size(); i++) {
        long share = (i == linePaise.size() - 1) ? discountPaise - given
                   : Math.round((double) discountPaise * linePaise.get(i) / total);   // round half up per line
        shares.add(share); given += share;
    }
    return shares;
}
```

!!! warning "Discounts change refunds and tax"
    Store each line's discount share on the order line. Returns refund the **net** amount, and GST is
    calculated on the net amount. See [Priya's bill](../how-it-works/pricing-tax-and-payments.md#gst-tax-inside-the-price).

## Jira

Epic `SVC-promotion` · one story per feature above (`SVC-promotion-<feature id>`) · one story per step
(`SVC-promotion-T1` … `T5`) with a sub-task per task. Labels: `growth`, `svc-promotion`, `week-22`,
`sprint-11`.
