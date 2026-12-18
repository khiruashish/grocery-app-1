# Business Models

<div class="gp-banner" markdown>
**Short answer:** there are three ways to run an online store. **Inventory** (you buy the goods and
resell them), **marketplace** (other sellers sell through you and you take a fee), and **quick commerce**
(inventory, but in small stores close to customers for 10–30 minute delivery). Most big players mix them.
</div>

## 1. The inventory model: "we buy, we sell"

The platform **buys stock from suppliers**, stores it in its own warehouses, and sells it to customers.
It owns the goods until the customer pays.

```mermaid
flowchart LR
  B[Brand / farmer] -->|sells stock on 30-day credit| P[Platform warehouse]
  P -->|sells at a markup| C((Customer))
```

| | |
|---|---|
| **Earns from** | The **margin**: selling price minus buying price, plus supplier marketing money |
| **Controls** | Price, quality, freshness, packaging, delivery promise |
| **Risk** | Unsold stock. If 200 kg of tomatoes rot, the platform pays for them |
| **Good for** | Groceries and fresh food, where quality control matters most |
| **Example** | BigBasket's own warehouses and its "BB Now" dark stores |

**Example:** BigBasket buys 5 kg atta packs from a mill at ₹205 each and sells them at ₹245.
Margin: ₹40 per pack (about 16%), before paying for storage, packing, and delivery.

## 2. The marketplace model: "they sell, we connect"

The platform **owns no stock**. Independent sellers list their products, and the platform provides the
website, the customers, payments, and often warehousing and delivery as **paid services**.

```mermaid
flowchart LR
  S1[Seller A] --> P[Platform<br/>website, payments, logistics]
  S2[Seller B] --> P
  S3[Seller C] --> P
  P --> C((Customer))
  P -. "commission + fees" .-> P
```

| | |
|---|---|
| **Earns from** | **Commission** (a % of each sale), fixed fees, shipping and warehousing fees, advertising |
| **Controls** | The rules, the search ranking, the customer experience; not the price |
| **Risk** | Low stock risk; high trust risk (one bad seller hurts the whole platform) |
| **Good for** | Huge catalogs: electronics, fashion, books, millions of SKUs |
| **Example** | Flipkart and Amazon.in for most categories |

!!! info "Why Flipkart and Amazon are marketplaces in India"
    India's foreign direct investment (FDI) rules allow **foreign-owned** e-commerce companies to run a
    **marketplace** but not to own the stock they sell to consumers (with limited exceptions, such as food
    products made in India). Flipkart (majority-owned by Walmart) and Amazon India are foreign-owned, so
    their main storefronts are marketplaces. Groceries are a special case, which is why their grocery
    services have their own structures. Indian-owned players (BigBasket under Tata, for example) can hold
    inventory.

## 3. Quick commerce: "inventory, 2 km away"

Quick commerce (Blinkit, Zepto, Swiggy Instamart, BB Now, Flipkart Minutes, Amazon Now) is the inventory
model squeezed into **dark stores**: small warehouses of about 3,000–6,000 sq ft, each serving a radius of
about 2–3 km, stocking a few thousand fast-moving items.

| | Scheduled delivery | Quick commerce |
|---|---|---|
| Promise | A 2-hour slot, today or tomorrow | 10–30 minutes, now |
| Stock held in | Big city warehouse (lakhs of sq ft) | Many small dark stores |
| Range | 20,000–40,000 SKUs | 3,000–8,000 SKUs |
| Orders per rider trip | Many (a route) | Usually one |
| Hardest problem | Route planning | Having the right stock in the right store |

## 4. Hybrids: what the big players really do

| Company | Mix (simplified) |
|---|---|
| **BigBasket** | Inventory model; scheduled delivery from large warehouses plus BB Now dark stores |
| **Flipkart** | Marketplace for most categories; its own logistics arm (Ekart); Flipkart Minutes for quick commerce |
| **Amazon.in** | Marketplace; "Fulfilled by Amazon" warehouses and delivery as a service for sellers; Amazon Fresh for groceries; Amazon Now for quick commerce |

**This playbook builds the inventory + quick commerce model first** (one store owns the stock), and adds
the marketplace parts (sellers, settlement) after launch. See
[How many microservices](../start/how-many-microservices.md).

## Unit economics: does one order make money?

"Unit economics" means: **for one order, how much is left after paying for everything that order
caused?** This number decides whether the business survives.

Here is Priya's order (₹501 of items, ₹50 coupon, she pays ₹451) in a quick commerce model:

| | Amount | Why |
|---|---|---|
| Gross margin on the items | **+ ₹90** | About 18% of ₹501: selling price minus buying price |
| Supplier-paid ads & placement | **+ ₹15** | Brands pay to appear at the top of search and on banners |
| Delivery fee charged | ₹0 | Free above ₹199 |
| Coupon (platform-funded) | **− ₹50** | The ₹50 off comes out of the platform's pocket |
| Rider cost | **− ₹35** | Pay per delivery, including fuel incentives |
| Picking & packing labour | **− ₹12** | Store staff time for 5 lines |
| Packaging | **− ₹5** | Bag, ice pack for the milk |
| Dark store rent & power (share) | **− ₹20** | Fixed monthly cost spread over all orders |
| Payment cost | ₹0 | UPI to merchants currently has zero MDR in India; a card would cost ~1–2% |
| Wastage allowance | **− ₹6** | Some bananas and milk will expire unsold |
| **Contribution per order** | **− ₹23** | |

This order **loses money**, almost entirely because of the coupon. Without it, the order makes about
**+ ₹27**. That's why real apps:

- set a **minimum order value** and charge a **small-cart fee** below it (BR-02, BR-03);
- add **handling fees** and **surge fees** at peak times;
- push **higher-margin items** (private labels, snacks) and **ads**;
- make coupons **brand-funded** where they can (the brand pays for the discount, not the platform);
- try to raise **orders per hour per rider** and **orders per day per store**, because the fixed costs
  get spread thinner.

!!! tip "The three numbers investors ask about"
    **AOV** (average order value: bigger baskets spread fixed costs), **contribution margin per order**
    (the table above), and **frequency** (orders per customer per month). Your analytics service should
    report all three from day one.
