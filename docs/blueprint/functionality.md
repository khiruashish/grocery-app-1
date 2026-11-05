# Functionality Catalog

<div class="gp-banner" markdown>
This is the output of **Days 1–4**. Tags: **MVP** = needed to launch · **Later** = after launch. Each line
becomes one or more user stories in your backlog.
</div>

## Personas

| Persona | App | Main goal |
|---|---|---|
| **Customer** | Flutter app (Android/iOS), Angular web | Find groceries fast, pay, and get them delivered on time |
| **Seller** | Angular seller portal | List products, manage stock and price, get paid |
| **Rider** | Flutter rider app | Pick up orders and deliver them, then see earnings |
| **Store / ops staff** | Angular admin console | Pick and pack orders, manage dark stores and slots |
| **Admin** | Angular admin console | Catalog, users, offers, refunds, reports |
| **Support agent** | Angular admin console | Resolve complaints and issue refunds |

## Customer

=== "Account & address"

    | Feature | Tag | Service |
    |---|---|---|
    | Sign up / log in with mobile OTP | MVP | identity |
    | Google / Apple sign-in | Later | identity |
    | Manage multiple addresses, pick one on a map | MVP | identity |
    | Check whether a pincode/location is serviceable | MVP | serviceability |
    | Profile, preferences, delete account | MVP | identity |

=== "Browse & search"

    | Feature | Tag | Service |
    |---|---|---|
    | Home page with banners and category grid | MVP | catalog |
    | Category → sub-category → product list | MVP | catalog |
    | Search with autocomplete, typo tolerance | MVP | search |
    | Filters (brand, price, discount) and sort | MVP | search |
    | Product detail: images, pack sizes, MRP vs price | MVP | catalog + pricing |
    | Show only items in stock at *my* dark store | MVP | inventory + serviceability |
    | "Frequently bought together", recommendations | Later | recommendation |
    | Recipes → add all ingredients to cart | Later | recipe |

=== "Cart & checkout"

    | Feature | Tag | Service |
    |---|---|---|
    | Add / remove / update quantity, max-per-order limits | MVP | cart |
    | Cart survives login (guest cart merge) | MVP | cart |
    | Price, GST, delivery fee breakdown | MVP | pricing |
    | Choose a delivery slot or "instant 10–30 min" | MVP | serviceability |
    | Pay by UPI, card, net-banking, cash on delivery | MVP | payment |
    | Apply coupon codes | Later | promotion |
    | Wallet / cashback / loyalty points | Later | wallet-ledger, loyalty |
    | Tip the rider | Later | payment |

=== "Orders & after-sales"

    | Feature | Tag | Service |
    |---|---|---|
    | Order confirmation + SMS/push | MVP | order, notification |
    | Live order status and rider tracking on a map | MVP | order, delivery |
    | Order history, reorder | MVP | order |
    | Cancel before dispatch → automatic refund | MVP | order, payment |
    | Return / replace a damaged item with a photo | Later | returns |
    | Rate products and the delivery | Later | review-rating |
    | Help & support chat, raise a ticket | Later | support |
    | Subscriptions (daily milk, weekly fruit) | Later | subscription |

## Seller

| Feature | Tag | Service |
|---|---|---|
| Seller sign-up, KYC (PAN, GSTIN, bank account) | Later | seller |
| List products / map to catalog SKUs | Later | catalog, seller |
| Update price and stock (single + bulk CSV) | Later | pricing, inventory |
| See orders, mark ready to ship | Later | order, fulfillment |
| Payout statements, commission, TDS/TCS | Later | settlement |

!!! note "MVP is single-seller"
    For launch, **you are the only seller** (an inventory model like BigBasket). The seller portal and
    marketplace payouts come after launch, so most of Phase 11 is about turning the app into a
    marketplace.

## Rider

| Feature | Tag | Service |
|---|---|---|
| Log in, go online/offline | MVP | identity, delivery |
| Receive an assigned order, accept it | MVP | delivery |
| Navigate to the customer, share live location | MVP | delivery |
| Proof of delivery (OTP from the customer) | MVP | delivery |
| Collect cash for COD orders | MVP | delivery, payment |
| Earnings and incentives | Later | settlement |

## Store ops & admin

| Feature | Tag | Service |
|---|---|---|
| Catalog management: categories, products, images | MVP | catalog |
| Stock receiving and adjustments per dark store | MVP | inventory |
| Price management | MVP | pricing |
| Delivery zones (draw a polygon), slots, capacity | MVP | serviceability |
| Order queue: pick → pack → hand to rider | MVP | order (fulfillment later) |
| Refunds and order lookup | MVP | order, payment |
| Coupons and offers | Later | promotion |
| Dashboards: GMV, orders/hour, fill rate | Later | analytics |

## Non-functional requirements (Day 4)

| Area | Target for MVP |
|---|---|
| Scale | 10k daily orders, 1k concurrent users, 50k SKUs, 5 cities |
| Latency | p95 < 300 ms for browse; < 2 s for checkout end to end |
| Availability | 99.9% for browse/cart/checkout |
| Correctness | No overselling; no lost payments; money is never a floating-point number |
| Security | OTP rate limits, OWASP Top 10, PCI handled by the payment gateway (no card data stored) |
| Compliance | GST invoices, DPDP Act (Indian data protection), FSSAI licence shown for food |
