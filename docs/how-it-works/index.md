# How It Works

<div class="gp-banner" markdown>
**Before you build an app like BigBasket, Flipkart, or Amazon, understand how the business works.** This tab
explains it from the ground up, without code: who the players are, how money and goods move, and what
happens in the 10 minutes (or 2 days) between "Place order" and the doorbell. Every page follows **one
example order** so you can see each part of the system doing its job.
</div>

## The one-sentence version

An online grocery store **holds a promise**: *"these items, at this price, can reach this address by this
time"*. Everything else (catalog, inventory, pricing, payments, delivery) exists to keep that promise
true, quickly and profitably, for millions of people at once.

## The four things that move

Every e-commerce business is four flows running side by side. If you remember nothing else, remember
these:

| Flow | What moves | Example |
|---|---|---|
| **Information** | Products, prices, stock, order status | "Atta 5 kg: ₹245, 12 in stock at the Koramangala store" |
| **Goods** | Physical items, from farm or factory to the doorstep | A sack of atta travels factory → warehouse → dark store → Priya |
| **Money** | Payments, refunds, seller payouts, taxes | Priya pays ₹451 by UPI; the platform pays the brand, the rider, and the GST |
| **Trust** | Ratings, returns, delivery promises, support | "Delivered in 11 minutes"; a squashed tomato is refunded with one tap |

```mermaid
flowchart LR
  S[Suppliers<br/>farms, brands] -->|goods| W[Warehouse]
  W -->|goods| D[Dark store]
  D -->|goods| C((Customer))
  C -->|money| P[Platform]
  P -->|money| S
  P -->|money| R[Riders]
  C <-->|information| P
```

## Who is involved

| Player | What they want | What they do in the system |
|---|---|---|
| **Customer** | The right items, fast, cheap, fresh | Browses, orders, pays, rates, returns |
| **Platform** (BigBasket, Flipkart, Amazon) | Repeat customers and a profit per order | Runs the app, sets rules, moves the money |
| **Supplier / brand** | Volume and timely payment | Ships stock in, gets paid on credit terms |
| **Seller** (marketplace only) | Sales without running a website | Lists products, ships orders, gets paid minus fees |
| **Store staff** | A clear list of what to pick and pack | Receive stock, pick orders, pack bags |
| **Rider** | Many deliveries per hour, short distances | Accepts tasks, picks up, delivers, collects cash |
| **Payment gateway & banks** | Fees for moving money safely | Run UPI, cards, net banking, refunds |
| **Government** | Taxes and consumer protection | GST, MRP rules, FDI rules, invoices |

## Our example order

On a Tuesday evening, **Priya** in Koramangala, Bengaluru (pincode 560034) opens the app and orders:

| Item | Qty | Price |
|---|---|---|
| Toned milk, 1 L pouch | 2 | ₹54 each |
| Whole wheat atta, 5 kg | 1 | ₹245 |
| Bananas (Robusta), about 1 kg | 1 | ₹49 |
| Dishwash liquid, 500 ml | 1 | ₹99 |

She applies a ₹50 coupon and pays **₹451** by UPI. Eleven minutes later, a rider hands her the bag.

!!! note "Prices in this tab are made up"
    The prices, fees, and percentages here are **illustrative**, chosen to make the arithmetic easy to
    follow. They are not the real prices or terms of any company. Tax and legal points describe India
    and change over time: check the current rules before you rely on them.

## Read in this order

<div class="grid cards" markdown>

-   :material-store-outline:{ .lg .middle } __1 · Business models__

    ---

    Inventory vs marketplace vs quick commerce. Why Flipkart and Amazon run marketplaces in India and
    BigBasket can hold stock. How a single order makes (or loses) money.

    [:octicons-arrow-right-24: Read](business-models.md)

-   :material-map-marker-path:{ .lg .middle } __2 · The life of an order__

    ---

    Priya's order minute by minute, from opening the app to the doorbell, and which part of the system
    acts at each step.

    [:octicons-arrow-right-24: Read](order-journey.md)

-   :material-tag-multiple-outline:{ .lg .middle } __3 · Catalog & search__

    ---

    Products, SKUs, listings, categories, and how a search for "atta" finds the right 20 items out of
    20,000.

    [:octicons-arrow-right-24: Read](catalog-and-search.md)

-   :material-warehouse:{ .lg .middle } __4 · Inventory & supply chain__

    ---

    How goods get from a farm to a dark store shelf, how stock is counted and reserved, and why
    perishables are the hardest part.

    [:octicons-arrow-right-24: Read](inventory-and-supply-chain.md)

-   :material-cash-multiple:{ .lg .middle } __5 · Pricing, tax & payments__

    ---

    MRP, selling price, GST, fees and coupons, worked out line by line, then how a UPI payment actually
    moves money.

    [:octicons-arrow-right-24: Read](pricing-tax-and-payments.md)

-   :material-moped:{ .lg .middle } __6 · Delivery & returns__

    ---

    Serviceability, slots vs 10-minute delivery, picking and packing, rider assignment, tracking, and
    returns.

    [:octicons-arrow-right-24: Read](delivery-and-returns.md)

-   :material-account-tie-outline:{ .lg .middle } __7 · Marketplace & sellers__

    ---

    How Flipkart and Amazon onboard sellers, decide which seller wins the sale, and pay them, with a
    worked payout.

    [:octicons-arrow-right-24: Read](marketplace-and-sellers.md)

-   :material-lightning-bolt-outline:{ .lg .middle } __8 · Scale & big sale days__

    ---

    What changes when 10 million people open the app at midnight for a sale, and how this maps to the
    services in this playbook.

    [:octicons-arrow-right-24: Read](scale-and-sale-days.md)

-   :material-book-alphabet:{ .lg .middle } __Glossary__

    ---

    Every term in this tab (SKU, GRN, FEFO, MRP, TCS, buy box…) in plain words, with links to where
    it's explained.

    [:octicons-arrow-right-24: Open](glossary.md)

</div>
