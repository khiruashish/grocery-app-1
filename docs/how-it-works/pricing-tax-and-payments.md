# Pricing, Tax & Payments

<div class="gp-banner" markdown>
This page works out **Priya's bill line by line**, explains the Indian rules behind it (MRP and GST), and
then follows her ₹451 from her bank account to everyone who gets a share of it.
</div>

## MRP: the legal ceiling

In India, packaged goods must show an **MRP** (Maximum Retail Price, including all taxes). Under the legal
metrology rules, nobody may sell a packaged item **above** its MRP, online or offline. Platforms sell
**at or below** MRP and show the difference as the discount.

| | Atta 5 kg |
|---|---|
| MRP (printed on the pack) | ₹290 |
| Selling price | ₹245 |
| "You save" | ₹45 (16% off) |

Loose produce (bananas) has no MRP, so its price is set freely and often changes daily.

## How the price is decided

The selling price comes from several inputs:

- **Cost** from the supplier, plus the target margin.
- **Competitor prices** (other apps, the local kirana store).
- **Supplier-funded discounts:** the brand pays the platform to sell at a lower price for a week.
- **Store and city:** prices can differ by city, and even by store.
- **Stock and expiry:** markdowns for items close to expiry.

Prices are stored **per SKU, per store or city**, with a start and end time, so a sale can start at
midnight without anyone pressing a button.

## Priya's bill

| Item | Qty | Price | Line total |
|---|---|---|---|
| Toned milk 1 L | 2 | ₹54 | ₹108.00 |
| Whole wheat atta 5 kg | 1 | ₹245 | ₹245.00 |
| Bananas ~1 kg | 1 | ₹49 | ₹49.00 |
| Dishwash liquid 500 ml | 1 | ₹99 | ₹99.00 |
| **Item total** | | | **₹501.00** |
| Delivery fee (free at ₹199 or more) | | | ₹0.00 |
| Coupon `FLAT50` (₹50 off on ₹499 or more) | | | − ₹50.00 |
| **Priya pays** | | | **₹451.00** |

### Fees platforms add

| Fee | When | Typical rule (illustrative) |
|---|---|---|
| Delivery fee | Small orders | ₹25 below ₹199, free above |
| Small-cart fee | Very small orders | ₹15 below ₹99 |
| Handling / platform fee | Every order | A few rupees per order |
| Surge / rain fee | Peak hours, bad weather | Pays riders more when demand is high |

## GST: tax inside the price

Prices shown to Indian consumers **include GST**. The invoice must show how much of the price is tax. GST
depends on the item, and within one state it splits into two equal halves: **CGST** (central) and **SGST**
(state). Between states it's a single **IGST**.

To find the tax inside a price: **taxable value = price ÷ (1 + rate)**, and **tax = price − taxable value**.

The coupon reduces what Priya paid for each line, so it also reduces the tax. The ₹50 is **split across
the lines in proportion to their value** (this also matters for refunds: see below).

| Item | Line total | Coupon share | Net paid | GST rate* | Taxable value | GST | CGST | SGST |
|---|---|---|---|---|---|---|---|---|
| Milk | 108.00 | 10.78 | 97.22 | 0% | 97.22 | 0.00 | 0.00 | 0.00 |
| Atta | 245.00 | 24.45 | 220.55 | 5% | 210.05 | 10.50 | 5.25 | 5.25 |
| Bananas | 49.00 | 4.89 | 44.11 | 0% | 44.11 | 0.00 | 0.00 | 0.00 |
| Dishwash | 99.00 | 9.88 | 89.12 | 18% | 75.53 | 13.59 | 6.80 | 6.79 |
| **Total** | **501.00** | **50.00** | **451.00** | | **426.91** | **24.09** | **12.05** | **12.04** |

\* *Illustrative rates. Fresh milk and fresh fruit are generally exempt; packaged staples and household
products are taxed. GST rates are revised from time to time (for example, the 2025 rate changes), so the
pricing service must read rates from a table with effective dates, never from code.*

!!! warning "Work in paise, round once per line"
    ₹220.55 ÷ 1.05 = ₹210.0476… Store every amount as **whole paise** (`22055`) and decide one rounding rule
    (round half up, per line). If you use floating point, totals drift by a paisa and invoices won't add up.
    See [Database design](../blueprint/database-design.md#conventions-decide-once-use-everywhere).

## How a UPI payment moves money

UPI is how most Indians pay online. Here is Priya's ₹451:

```mermaid
sequenceDiagram
  autonumber
  participant App as Grocery app
  participant PS as Platform payment service
  participant PG as Payment gateway<br/>(Razorpay, Cashfree…)
  participant UPI as Priya's UPI app
  participant Bank as Priya's bank
  App->>PS: Create payment ₹451 for checkout 7f9c
  PS->>PG: Create order ₹451 (idempotency key)
  PG-->>PS: Gateway order id
  PS-->>App: Payment details
  App->>UPI: Open UPI app with the ₹451 request
  UPI->>Bank: Priya enters UPI PIN
  Bank-->>PG: Debited ₹451 (via NPCI)
  PG-->>App: "Success" (the phone's view)
  PG->>PS: Webhook: payment.captured (signed)
  PS->>PS: Verify signature, store event, publish payment.succeeded
```

Key ideas:

- **The gateway** is the company that connects the platform to UPI, cards, and net banking. The platform
  never sees card numbers or UPI PINs.
- **The webhook is the truth.** The app's "success" screen can be lost, faked, or delayed. The platform
  only acts on the **signed** server-to-server webhook, and checks the signature.
- **Webhooks can arrive twice.** Store each webhook's id and ignore repeats, or Priya might get two orders.
- **Reconciliation:** a job asks the gateway about any payment stuck in "pending" for more than a few
  minutes. Every night, the platform matches its records against the gateway's settlement report, rupee
  for rupee.
- **Settlement:** the gateway doesn't pay the platform instantly. It collects the day's payments and
  transfers them to the platform's bank account, usually the next working day (T+1), minus its fee.

### Other ways to pay

| Method | How it works | Cost to platform (rough) |
|---|---|---|
| UPI | Bank-to-bank, instant | Currently 0% MDR for most merchant payments |
| Debit / credit card | Card network (Visa, Mastercard, RuPay); may need OTP | About 1–2% |
| Net banking | Redirect to the bank's site | A small % or flat fee |
| Wallet (platform's own) | Balance held by the platform; needs RBI rules for prepaid instruments | Internal |
| **Cash on delivery (COD)** | Rider collects cash or a UPI scan at the door | Cash handling + higher cancellation risk |

COD is popular in India but risky: people refuse orders at the door. Platforms limit COD (e.g. only for
orders ≤ ₹2,000 and for customers with a past delivered order: BR-04), and riders must deposit cash daily,
which the platform reconciles.

## Where Priya's ₹451 goes

In the inventory model (the platform owns the goods), roughly:

```mermaid
flowchart LR
  P[Priya pays ₹451] --> G[Gateway<br/>₹0 fee on UPI]
  G --> PL[Platform's bank account]
  PL --> T[GST to government<br/>₹24.09 output tax,<br/>minus input tax credit]
  PL --> SUP[Suppliers<br/>for the goods, on credit terms]
  PL --> R[Rider payout]
  PL --> OPS[Rent, staff, packaging]
  PL --> M[What's left: margin]
```

In the marketplace model, most of it goes to the **seller**, minus the platform's fees and some taxes the
platform must withhold. See [the worked seller payout](marketplace-and-sellers.md#getting-paid-a-worked-payout).

## Refunds

A refund sends money back **the way it came**: UPI to the same UPI account, card to the same card. The
gateway takes a few hours (UPI) to 5–7 working days (cards). For speed, many apps offer an **instant refund
to the app wallet** instead. Refunds can be **full** (order cancelled) or **partial** (one item missing).

**In this playbook:** pricing-service (Days 36–38), payment-service (Days 46–49).
