# After Launch · Growth (Weeks 21+)

<div class="gp-banner" markdown>
After launch, plan in **weeks, not days**. Each service still starts from `service-template` and follows
the same rhythm: schema → domain rules → APIs → events → tests. Let **real customer data** decide the
order. The sequence below is a sensible default.
</div>

| Week | Build | Why now |
|---|---|---|
| 21 | **Fix & stabilise**: top bugs from launch, performance, support tooling | Launch always uncovers surprises |
| 22 | **promotion-service**: coupons, first-order offer, BuyXGetY, caps | Growth marketing needs coupons |
| 23 | **wallet-ledger-service**: double-entry wallet, cashback, faster refunds to wallet | Cheaper refunds; cashback offers |
| 24 | **returns-service** + **review-rating-service** | Trust: damaged-item replacement and ratings |
| 25 | **support-service**: tickets, order-linked chat, refunds by agents | Support volume grows with orders |
| 26–27 | **seller-service** + seller portal (Angular): onboarding, KYC, listings | Start the **marketplace** |
| 28 | **fulfillment-service**: pick/pack per dark store, substitutions | More stores, more volume |
| 29–30 | **settlement-service**: commissions, TDS/TCS, seller payouts | Sellers need to get paid |
| 31 | **search-service** extraction + ranking improvements | Search is the #1 revenue driver |
| 32 | **subscription-service**: daily milk, weekly fruit baskets | Recurring revenue |
| 33 | **recommendation-service**: frequently bought together, "buy again" | Bigger baskets |
| 34 | **loyalty-service**: points, tiers, membership | Retention |
| 35 | **recipe-service**: recipes → add all ingredients | Differentiation |
| 36 | **analytics-service**: GMV, cohorts, fill rate, delivery SLA dashboards | Decide with data |
| 37–38 | **assistant-service**: AI shopping assistant ("ingredients for paneer butter masala for 4") | Differentiation |
| 39 | **bff-web / bff-mobile / bff-admin**: one aggregated API per app | Fewer round-trips on mobile |
| 40 | **Multi-city scale-out**: more stores, read replicas, partitioning, DR drills | Expansion |

## Weekly rhythm after launch

- [ ] **Monday:** review last week's metrics (orders, conversion, delivery time, NPS) and choose the week's goal
- [ ] **Tuesday–Thursday:** build, with tests, behind a feature flag
- [ ] **Friday:** release, watch the dashboards, write a short changelog
