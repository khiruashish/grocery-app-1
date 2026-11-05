# How Many Microservices?

<div class="gp-banner" markdown>
**Short answer:** you need **12 to launch**: 11 domain services plus the API gateway. At full scale you
have **about 26 domain services**, plus one BFF (backend-for-frontend) per app type. Don't build them all at once.
</div>

## How to find service boundaries

A service should own **one business capability and its data**. Ask three questions:

1. **Does it have its own vocabulary?** A "product" in the catalog isn't the same thing as a "stock item"
   in inventory.
2. **Does it change for its own reasons?** Pricing rules change weekly. The identity model almost never
   changes.
3. **Does it need to scale on its own?** Search and cart get 100× the traffic of seller onboarding.

If the answer is yes to two of the three, it's probably its own service.

## MVP: 12 services to launch

| # | Service | Owns | Database | Phase / Days |
|---|---|---|---|---|
| 1 | **api-gateway** | routing, JWT validation, rate limits | Redis | 4 · 24 |
| 2 | **identity-service** | users, roles, addresses, OTP login | PostgreSQL | 5 · 26–28 |
| 3 | **catalog-service** | categories, brands, products, SKUs, images | PostgreSQL | 5 · 29–32 |
| 4 | **serviceability-service** | pincodes, delivery zones, dark stores, slots | PostgreSQL + PostGIS | 5 · 33–35 |
| 5 | **pricing-service** | MRP, selling price, GST, delivery fee | PostgreSQL | 5 · 36–38 |
| 6 | **inventory-service** | stock per store, reservations | PostgreSQL | 5 · 39–42 |
| 7 | **cart-service** | carts, saved-for-later | Redis + PostgreSQL | 5 · 43–45 |
| 8 | **payment-service** | payment intents, UPI/card gateway, refunds | PostgreSQL | 6 · 46–49 |
| 9 | **order-service** | orders, order lines, status history | PostgreSQL | 6 · 50–53 |
| 10 | **checkout-orchestrator** | checkout saga (reserve → price → pay → confirm) | PostgreSQL | 6 · 54–60 |
| 11 | **delivery-service** | riders, assignment, live tracking | PostgreSQL + Redis | 7 · 61–65 |
| 12 | **notification-service** | SMS, push, email, templates | PostgreSQL | 7 · 66–67 |

Search runs on **OpenSearch** inside catalog for the MVP (Days 68–70). It becomes its own
`search-service` after launch.

## Full scale: the services you add after launch

| Group | Services |
|---|---|
| **Marketplace** | seller-service (onboarding, KYC), settlement-service (seller payouts), fulfillment-service (pick/pack in dark stores) |
| **Money** | wallet-ledger-service (double-entry wallet & cashback), promotion-service (coupons, offers) |
| **After-sales** | returns-service, review-rating-service, support-service (tickets) |
| **Growth** | search-service, recommendation-service, subscription-service (daily milk), loyalty-service, recipe-service |
| **Intelligence** | analytics-service, assistant-service (AI shopping assistant) |
| **Edge** | bff-web, bff-mobile, bff-admin (one per app type) |

That's 11 MVP domain services + 15 added later = **26 domain services**, plus the gateway and 3 BFFs.

## Service map

```mermaid
flowchart TB
  subgraph Clients
    W[Angular web] --- M[Flutter Android/iOS] --- S[Seller portal] --- A[Admin console]
  end
  Clients --> GW[API gateway]
  GW --> ID[identity] & CAT[catalog] & CART[cart] & CO[checkout-orchestrator] & ORD[order]
  CO --> INV[inventory] & PRC[pricing] & PAY[payment] & ORD
  ORD -. events .-> DEL[delivery]
  ORD -. events .-> NOT[notification]
  CAT --> SV[serviceability]
  classDef mvp fill:#2e7d32,color:#fff,stroke:#1b5e20;
  class GW,ID,CAT,CART,CO,ORD,INV,PRC,PAY,DEL,NOT,SV mvp;
```

!!! question "Should I start with a modular monolith instead?"
    If you're **completely new to microservices**, that's a valid choice. Build one Spring Boot app with
    one package per service and one schema per package, then split it later. This playbook builds real
    microservices from the start, but keeps them in **one Git monorepo** with shared Gradle build logic.
    That gives you most of the convenience of a monolith.
