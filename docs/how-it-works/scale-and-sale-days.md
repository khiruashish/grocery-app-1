# Scale & Big Sale Days

<div class="gp-banner" markdown>
Everything on the previous pages works fine for 100 orders a day. This page explains what changes at
**1 million orders a day**, and on the worst day of the year: a big sale that starts at midnight. It
ends by mapping every idea in this tab to the services you'll build in this playbook.
</div>

## Traffic isn't flat

| Pattern | Example | What it means for the system |
|---|---|---|
| Daily peaks | Groceries: 7–10 am and 6–10 pm | Riders and packers on shift must match the peak, not the average |
| Weekly peaks | Weekend mornings | More big baskets |
| Weather | First rain of the season | Orders jump while riders slow down |
| Festivals | Diwali, Holi, Raksha Bandhan, Eid | Specific items (sweets, colours, dry fruits) sell 10× |
| **Sale events** | Flipkart's Big Billion Days, Amazon's Great Indian Festival | Traffic at the start can be **tens of times** normal |

## What happens at midnight on a sale day

At 11:59 pm, millions of people have the app open on the sale page. At 12:00, they all tap at once.

```mermaid
flowchart LR
  U[Millions of users] --> CDN[CDN<br/>images, static pages]
  U --> GW[API gateway<br/>rate limits, queue]
  GW --> CACHE[(Cache<br/>product pages, prices)]
  GW --> INV[Inventory<br/>the real bottleneck]
  GW --> CO[Checkout]
  CO --> PAY[Payment gateways<br/>several, with failover]
```

The problems, and how big platforms handle them:

| Problem | Fix |
|---|---|
| **Everyone reads the same product pages** | Serve pages, images, and prices from a **CDN** and **cache**. Prices are loaded into the cache before the sale and switched on by a scheduled time, not by an admin pressing a button |
| **Everyone wants the same 1,000 phones** | Inventory for "hot" items is the bottleneck: one database row, millions of buyers. Split the stock into **buckets** (e.g. 10 rows of 100 units each), so buyers don't all queue on one row |
| **Too many requests at once** | A **waiting room** or **queue** in front of checkout: "You're in line, about 2 minutes". Better than errors |
| **One slow service makes everything slow** | **Timeouts** and **circuit breakers**: if recommendations are slow, show the page without them |
| **Payment gateway overloaded** | Use **several gateways** and route payments away from one that is failing |
| **Bots buying everything** | Rate limits per user and device, CAPTCHAs, purchase limits per account |
| **Not enough servers** | **Auto-scaling**, plus **pre-scaling** an hour before the sale (auto-scaling is too slow for a cliff) |

!!! tip "Rehearse the sale"
    Big platforms run **load tests** for weeks before a sale, at several times the expected traffic, and
    hold **"game days"** where they deliberately break things (kill a database, slow a gateway) to check
    the fallbacks work. Phase 10 of this playbook does a small version of this with k6.

## Numbers to get a feel for

A rough sense of scale, to help with design decisions (illustrative):

| | Small city launch | Large national platform |
|---|---|---|
| Orders per day | 1,000 | 1,000,000+ |
| Peak orders per second | ~1 | Hundreds to thousands |
| Product page views per order | ~20 | ~20 |
| Peak page views per second | ~20 | Tens of thousands+ |
| SKUs | 5,000 | Millions (marketplace) |
| Stores / warehouses | 1–3 | Hundreds to thousands |

The important lesson: **reads outnumber writes about 20 to 100 times**. Browsing is cheap and cacheable;
checkout is expensive and can't be cached. Design for both separately.

## Why microservices, and when

A large platform splits into services because **different parts have different load and change at
different speeds**: search gets 100× more traffic than seller onboarding, and pricing rules change weekly
while identity hardly changes. Each service can then scale, deploy, and fail on its own.

For a small team, start with the **12 MVP services** (or even a modular monolith; see
[How many microservices](../start/how-many-microservices.md)) and split further only when a part actually
needs it.

## Map: from this tab to the playbook

| Business idea (this tab) | Service that owns it | Built on |
|---|---|---|
| Can we deliver here? Which store? | serviceability-service | Days 33–35 |
| Login with phone OTP, addresses | identity-service | Days 26–28 |
| Products, SKUs, categories, images | catalog-service | Days 29–32 |
| Search and autocomplete | catalog + OpenSearch → search-service | Days 68–70 |
| MRP, selling price, GST, fees | pricing-service | Days 36–38 |
| On hand, reserved, available; movements | inventory-service | Days 39–42 |
| Cart | cart-service | Days 43–45 |
| UPI, cards, COD, refunds, webhooks | payment-service | Days 46–49 |
| Orders, statuses, invoices | order-service | Days 50–53 |
| The checkout saga | checkout-orchestrator | Days 54–60 |
| Riders, assignment, tracking, OTP | delivery-service | Days 61–65 |
| SMS, push, email | notification-service | Days 66–67 |
| Coupons and offers | promotion-service | After launch |
| Sellers, payouts, ledger | seller-, settlement-, wallet-ledger-service | After launch |
| Returns and support tickets | returns-service, support-service | After launch |
| Recommendations, forecasting, analytics | recommendation-, analytics-service | After launch |

## Where to go next

You now know what the system has to do and why. Continue with
[What to do first](../start/what-to-do-first.md), then the [Functionality catalog](../blueprint/functionality.md),
which lists all 225 features this tab describes, tagged MVP or Later.
