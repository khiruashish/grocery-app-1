# Solution · After Launch · Growth (Weeks 21–44)

<div class="gp-banner" markdown>
Every growth week follows the **same 5-day recipe**. Below is the recipe, then the key design decision for each
week: the one thing to get right. The features for each week are in the [growth plan](../plan/phase-11-growth.md).
</div>

## The 5-day recipe for any new service

| Day | Work |
|---|---|
| Mon | Copy `service-template` → migration `V1__init.sql` → domain model and rules with unit tests |
| Tue | Application use cases + infrastructure adapters → Testcontainers ITs |
| Wed | REST API (+ OpenAPI) + events via the outbox + consumers → contract tests |
| Thu | Angular (admin/seller) and Flutter screens behind a **feature flag** |
| Fri | Deploy to staging → E2E → production with the flag on for 10% → watch the dashboards |

## Key decisions per week

| Week | Service / theme | Get this right |
|---|---|---|
| 21 | Platform | Feature flags: start with a `feature_flag` table + a Redis cache, or OpenFeature + flagd. Remote config drives forced update and maintenance mode. |
| 22 | promotion | Model benefits as a **sealed interface** (`PercentOff`, `FlatOff`, `FreeDelivery`, `BuyXGetY`). Allocate the discount **per line** so returns refund correctly. Cap redemptions with reserve → commit → release, like inventory. |
| 23 | wallet-ledger | **Double-entry**: every movement is two rows (debit + credit) that sum to zero; balances are derived. Never `UPDATE balance = balance - x` without a ledger row. |
| 24 | returns, review-rating | Returns reverse the **allocated** line amount (after discounts), not the list price. Only verified buyers can review. |
| 25 | support | Link tickets to `orderId` and give agents refund limits (≤ ₹1,000 without approval). Masked calling goes through an Exotel/Knowlarity-type provider. |
| 26 | Engagement | Notify-me and price-drop alerts consume `inventory.availability.changed` and `pricing.price.changed`. Throttle them: at most 1 alert per user per SKU per day. |
| 27 | CMS & campaigns | Home layout as JSON "widgets" (banner, rail, grid) served per store and segment, so marketing changes need no app release. |
| 28–29 | seller | Seller KYC through verification APIs (PAN, GSTIN, penny-drop bank check). Seller offers map to catalog SKUs: one product, many offers, then a buy-box. |
| 30 | fulfillment | Pick path sorted by bin location; FEFO lot picking; substitutions need customer approval with a timeout (default: refund). |
| 31 | settlement | Payout = sales − commission and fees − GST on fees − TCS (0.5% of net taxable value under GST, since July 2024) − TDS (0.1% under section 194-O, since October 2024) − returns. Keep the rates in configuration with effective dates, because they change. Generate the payout from the ledger, not from orders, so it always reconciles. See the [settlement guide](../services/settlement.md). |
| 32 | Riders | Earnings per task (base + distance + surge + incentive) computed from `delivery.task.delivered` events. |
| 33 | search-service | Learning-to-rank later. First add query-understanding rules (brand detection, unit parsing like "1 kg") and click-through tracking. |
| 34 | subscription | A nightly scheduler creates the next day's orders at 10 pm with a pre-reserved slot; vacation mode skips dates; insufficient balance → push, then skip. |
| 35 | recommendation | Start simple: "frequently bought together" from co-occurrence in the last 90 days of orders. Use embeddings (pgvector) only after that works. |
| 36 | loyalty | Points are a second ledger (same double-entry rules). Membership is a subscription product with benefits read by pricing/promotion. |
| 37 | recipe | A recipe maps ingredients to *categories*, so the cart picks the in-stock SKU at the user's store. |
| 38 | analytics | Stream events to a warehouse (S3 + Athena, or ClickHouse). Never run analytics queries on service databases. |
| 39–40 | assistant | An LLM with **tool calls** to search, cart, and orders. It never invents products: it can only add SKUs returned by search. Log every tool call. |
| 41 | BFFs | One call per screen for mobile (home, PDP, cart). BFFs aggregate and own no data. |
| 42 | B2B & ads | Business GSTIN on invoices for input tax credit; ads as sponsored slots in search, ranked by relevance × bid. |
| 43 | Localisation, fraud | Use `intl`/ARB (Flutter) and `$localize` (Angular). Fraud rules: COD refusal rate, coupon abuse by device fingerprint, velocity limits. |
| 44 | Multi-city | Partition by city/store id, add read replicas for browse, and run a DR drill in a second region. |
