# All 26 Services

<div class="gp-banner" markdown>
**The complete platform, service by service.** The [Day-by-Day Plan](../plan/index.md) builds the **12 MVP
services** to launch. This tab takes you the rest of the way: the **15 domain services** added after
launch, the **3 BFFs**, and the **growth themes** that extend the MVP services. Each one has its
features with acceptance criteria, data model, API, events, a step-by-step build, and its **Jira epic,
stories, and tasks**.
</div>

!!! info "The MVP services are not changed here"
    The 11 MVP domain services and the API gateway stay exactly as the Plan and Solution tabs describe
    them. [MVP services at a glance](mvp-services.md) is a one-page summary that links back to them.
    Where a growth theme adds a feature to an MVP service (for example, Google sign-in in identity), the
    theme page says what to add, without changing the original build steps.

## Every component

| # | Component | Kind | Owns | Built | Guide |
|---|---|---|---|---|---|
| 1 | api-gateway | Edge | routing, JWT check, rate limits | Day 24 | [MVP](mvp-services.md) |
| 2 | identity-service | MVP | users, addresses, OTP login | Days 26–28 | [MVP](mvp-services.md) |
| 3 | catalog-service | MVP | categories, products, SKUs | Days 29–32 | [MVP](mvp-services.md) |
| 4 | serviceability-service | MVP | zones, dark stores, slots | Days 33–35 | [MVP](mvp-services.md) |
| 5 | pricing-service | MVP | prices, GST, fees | Days 36–38 | [MVP](mvp-services.md) |
| 6 | inventory-service | MVP | stock, reservations | Days 39–42 | [MVP](mvp-services.md) |
| 7 | cart-service | MVP | carts | Days 43–45 | [MVP](mvp-services.md) |
| 8 | payment-service | MVP | payments, refunds | Days 46–49 | [MVP](mvp-services.md) |
| 9 | order-service | MVP | orders, status history | Days 50–53 | [MVP](mvp-services.md) |
| 10 | checkout-orchestrator | MVP | the checkout saga | Days 54–60 | [MVP](mvp-services.md) |
| 11 | delivery-service | MVP | riders, tasks, tracking | Days 61–65 | [MVP](mvp-services.md) |
| 12 | notification-service | MVP | SMS, push, email | Days 66–67 | [MVP](mvp-services.md) |
| 13 | promotion-service | New | coupons, offers, redemptions | Week 22 | [Guide](promotion.md) |
| 14 | wallet-ledger-service | New | double-entry ledger, wallet, gift cards | Week 23 | [Guide](wallet-ledger.md) |
| 15 | returns-service | New | returns, missing-item claims | Week 24 | [Guide](returns.md) |
| 16 | review-rating-service | New | reviews, Q&A, ratings | Week 24 | [Guide](review-rating.md) |
| 17 | support-service | New | FAQ, tickets, chat, call-backs | Week 25 | [Guide](support.md) |
| 18 | seller-service | New | sellers, KYC, offers | Weeks 28–29 | [Guide](seller.md) |
| 19 | fulfillment-service | New | bins, lots, picking, QC | Week 30 | [Guide](fulfillment.md) |
| 20 | settlement-service | New | reconciliation, payouts, tax reports | Week 31 | [Guide](settlement.md) |
| 21 | search-service | New | search index, ranking | Week 33 | [Guide](search.md) |
| 22 | subscription-service | New | daily subscriptions | Week 34 | [Guide](subscription.md) |
| 23 | recommendation-service | New | personalised rails | Week 35 | [Guide](recommendation.md) |
| 24 | loyalty-service | New | membership, points, tiers | Week 36 | [Guide](loyalty.md) |
| 25 | recipe-service | New | recipes → cart | Week 37 | [Guide](recipe.md) |
| 26 | analytics-service | New | metrics, dashboards, A/B tests | Week 38 | [Guide](analytics.md) |
| 27 | assistant-service | New | AI shopping assistant | Weeks 39–40 | [Guide](assistant.md) |
| 28–30 | bff-web, bff-mobile, bff-admin | Edge | one API per app | Week 41 | [Guide](bff.md) |

**Count:** 11 MVP domain services + 15 new domain services = **26 domain services**, plus the gateway and
3 BFFs.

## Build order after launch

Follow the pages in this order. Each row is one week (one week = 5 working days; two weeks = one Jira
sprint).

| Week | Guide | Kind |
|---|---|---|
| 21 | [Platform & login](theme-platform.md) | Theme (extends identity, gateway) |
| 22 | [promotion-service](promotion.md) | New service |
| 23 | [wallet-ledger-service](wallet-ledger.md) | New service |
| 24 | [returns-service](returns.md) + [review-rating-service](review-rating.md) | New services |
| 25 | [support-service](support.md) | New service |
| 26 | [Engagement](theme-engagement.md) | Theme (extends cart, notification, catalog…) |
| 27 | [CMS & campaigns](theme-cms-campaigns.md) | Theme (extends catalog, notification) |
| 28–29 | [seller-service](seller.md) | New service |
| 30 | [fulfillment-service](fulfillment.md) | New service |
| 31 | [settlement-service](settlement.md) | New service |
| 32 | [Riders at scale](theme-riders.md) | Theme (extends delivery, settlement) |
| 33 | [search-service](search.md) | New service |
| 34 | [subscription-service](subscription.md) | New service |
| 35 | [recommendation-service](recommendation.md) | New service |
| 36 | [loyalty-service](loyalty.md) | New service |
| 37 | [recipe-service](recipe.md) | New service |
| 38 | [analytics-service](analytics.md) | New service |
| 39–40 | [assistant-service](assistant.md) | New service |
| 41 | [BFFs](bff.md) | Edge |
| 42 | [B2B & ads](theme-b2b-ads.md) | Theme |
| 43 | [Localisation & fraud](theme-localisation-fraud.md) | Theme |
| 44 | [Multi-city scale-out](theme-multi-city.md) | Theme |

## How the new services connect

```mermaid
flowchart LR
  subgraph MVP[MVP services]
    CAT[catalog] --- PR[pricing] --- INV[inventory] --- CART[cart]
    CO[checkout] --- PAY[payment] --- ORD[order] --- DEL[delivery] --- NOT[notification]
  end
  PROMO[promotion] --> PR
  CO --> PROMO
  WL[wallet-ledger] <--> PAY
  RET[returns] --> WL
  RET --> ORD
  SEL[seller] --> CAT
  SEL --> INV
  FUL[fulfillment] --> INV
  ORD -. events .-> FUL
  SET[settlement] --> WL
  DEL -. events .-> SET
  SRCH[search] -. events .- CAT
  SUB[subscription] --> CO
  LOY[loyalty] --> WL
  REC[recommendation] -. events .- ORD
  RCP[recipe] --> SRCH
  AN[analytics] -. all events .- MVP
  AST[assistant] --> SRCH
  AST --> CART
```

## How every guide is laid out

| Section | What it gives you |
|---|---|
| **Card** | Service name, build week, what it owns, its database, what it depends on, and its Jira epic |
| **Features** | Every catalog feature it delivers, with **acceptance criteria** (Given / When / Then). Each row is a Jira **story** |
| **Data model** | The first Flyway migration |
| **API** | Endpoints and who calls them |
| **Events** | What it publishes and consumes, using the [naming rule](../blueprint/api-and-events.md#event-naming) |
| **Build it step by step** | 5 or more steps, each with tasks and a **Done when** check. Each step is a Jira story; each task is a sub-task |
| **Key code** | The one piece of logic to get right |

Every step follows the [5-day recipe](../solution/phase-11-growth.md#the-5-day-recipe-for-any-new-service):
schema and domain → use cases and adapters → API and events → UI behind a feature flag → release.

## Jira

Everything in this tab is also a ready Jira backlog: **one epic per guide, one story per feature, one
story per build step, and one sub-task per task**. See [Jira backlog for this tab](jira.md).

## Glossary

New to terms like double-entry, FEFO, buy-box score, or shadow mode? See the
[glossary for this tab](glossary.md).
