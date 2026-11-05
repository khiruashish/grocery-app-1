# After Launch · Growth (Weeks 21–44)

<div class="gp-banner" markdown>
After launch, plan in **weeks, not days**. One week is 5 working days, about one Jira sprint every two weeks.
Each new service starts from `service-template` and follows the same rhythm: schema → domain rules →
APIs → events → tests → UI. Every **Later** feature in the [catalog](../blueprint/functionality.md) has a
week below. Let **real customer data** change the order.
</div>

| Week | Build | Feature IDs | Why now |
|---|---|---|---|
| 21 | **Stabilise + platform**: launch bugs, feature flags, maintenance mode, Google/Apple/email login | CUS-004, CUS-005, ADM-019, ADM-021 | Launch always uncovers surprises |
| 22 | **promotion-service**: coupons, best-coupon suggestion, deals of the day, combos, tiered pricing | CUS-032, CUS-065, CUS-066, CUS-078, ADM-013 | Growth marketing needs coupons |
| 23 | **wallet-ledger-service**: double-entry ledger, wallet, cashback, gift cards, BNPL, split pay, saved cards, rider tips | CUS-084, CUS-095–099, FIN-008 | Cheaper refunds and cashback offers |
| 24 | **returns-service + review-rating-service**: returns with photos, refund to wallet, reviews, Q&A, rider ratings, moderation | CUS-059, CUS-060, CUS-122, CUS-123, CUS-130, CUS-131, RID-017, ADM-016 | Trust |
| 25 | **support-service**: FAQ, chat, tickets, call-back, masked calling | CUS-113, CUS-132–135 | Support volume grows with orders |
| 26 | **Engagement**: wishlist, shopping lists, notify-me, price-drop alerts, recently viewed, referral, request a product, gifting, waitlist | CUS-016, CUS-023, CUS-034, CUS-049, CUS-056, CUS-062–064, CUS-088 | Bring customers back |
| 27 | **CMS & campaigns**: banner/home CMS, festival collections, segments, push/SMS/WhatsApp campaigns, inbox, abandoned cart | CUS-038, CUS-079, CUS-136, CUS-151, CUS-152, ADM-012, ADM-014 | Marketing without deploys |
| 28 | **seller-service** (part 1): registration, KYC, agreement, listing; split shipments | SEL-001–003, SEL-005, CUS-089, ADM-015 | Start the **marketplace** |
| 29 | **Seller portal** (part 2): dashboard, bulk listing, price/stock, orders, returns, performance, users, support | SEL-004, SEL-006–010, SEL-014, SEL-016, SEL-017 | Sellers run themselves |
| 30 | **fulfillment-service**: putaway, FEFO lots, cycle counts, reorder alerts, QC, substitutions, add-to-order, loose items, batching, surge mode | CUS-067, CUS-119, CUS-120, OPS-002, OPS-004–006, OPS-010, OPS-014, RID-016 | More stores, more volume |
| 31 | **settlement-service** (sellers & finance): gateway reconciliation, COD reconciliation, payouts, commission, invoices, tax reports | SEL-011–013, FIN-001, FIN-004, FIN-005, FIN-007 | Sellers need to get paid |
| 32 | **Riders at scale**: onboarding documents, shifts, earnings, incentives, payouts, SOS | RID-001, RID-003, RID-012–015, FIN-006 | Rider retention |
| 33 | **search-service** extraction: ranking, voice, barcode and image search | CUS-045–047 | Search drives most revenue |
| 34 | **subscription-service**: daily milk, vacation mode, prepaid balance | CUS-140–142 | Recurring revenue |
| 35 | **recommendation-service**: personalised home, trending, substitutes, frequently bought together | CUS-035, CUS-036, CUS-057, CUS-058 | Bigger baskets |
| 36 | **loyalty-service**: membership, points, tiers, scratch cards | CUS-143–146 | Retention |
| 37 | **recipe-service**: recipes → add all ingredients | CUS-037 | Differentiation |
| 38 | **analytics-service**: GMV, cohorts, store SLA dashboards, A/B testing | OPS-016, ADM-018, PLT-013 | Decide with data |
| 39–40 | **assistant-service**: AI shopping assistant ("ingredients for paneer butter masala for 4") | — | Differentiation |
| 41 | **bff-web / bff-mobile / bff-admin**: one aggregated API per app | — | Fewer round-trips on mobile |
| 42 | **B2B & ads**: business accounts with GSTIN, bulk pricing, credit terms, sponsored products | CUS-160–162, SEL-015 | New revenue lines |
| 43 | **Localisation, accessibility audit, fraud & risk** | CUS-012, PLT-012, ADM-023 | Reach and safety |
| 44 | **Multi-city scale-out**: more stores, read replicas, partitioning, DR drills | — | Expansion |

## Weekly rhythm after launch

- [ ] **Monday:** review last week's metrics (orders, conversion, delivery time, NPS); set the sprint goal in Jira
- [ ] **Tuesday–Thursday:** build, with tests, behind a feature flag
- [ ] **Friday:** release, watch the dashboards, write a short changelog, run the sprint review / retro (every 2nd week)

How to build each week is in [Solution → After Launch](../solution/phase-11-growth.md).
