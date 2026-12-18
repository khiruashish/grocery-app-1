# Marketplace & Sellers

<div class="gp-banner" markdown>
On Flipkart and Amazon, most items aren't sold by the platform. They're sold by **sellers**: lakhs of
businesses, from big brands to a two-person shop in Surat. This page explains how a seller joins, lists,
sells, ships, and gets paid, with a worked example of the money.
</div>

## A seller's journey

```mermaid
flowchart LR
  R[Register<br/>PAN, GSTIN, bank] --> K[KYC & verification]
  K --> L[List products<br/>or match existing ones]
  L --> S[Set price & stock]
  S --> O[Receive orders]
  O --> P[Pack & hand to courier<br/>or platform warehouse]
  P --> D[Delivered]
  D --> PAY[Paid after<br/>the return window]
```

### 1. Registration and KYC

A seller in India typically needs a **PAN**, a **GSTIN** (GST registration; required for most
categories), a **bank account**, and a pickup address. The platform verifies them (often automatically
against government records) before the seller can sell. Food sellers also need an **FSSAI** licence.

### 2. Listing: match or create

If the product already exists in the catalog (same barcode or brand + model), the seller **adds an offer**
to the existing page instead of creating a duplicate. Only new products need a new page, and those go
through **quality checks** (images, attributes, banned items, brand authorisation for some brands).

This is why the catalog separates **product/SKU** from **listing** (see
[Catalog & search](catalog-and-search.md#product-sku-listing-three-words-people-mix-up)).

### 3. Price and stock

The seller sets their own price (at or below MRP) and stock count, through a seller portal, a spreadsheet
upload, or an API from their own inventory software.

## Who wins the sale: the buy box

When 12 sellers offer the same SKU, the product page shows **one** "Add to cart" button. The seller behind
it wins almost all sales. The platform picks that seller using a score like this (simplified):

| Factor | Why |
|---|---|
| **Price** (including shipping) | Customers want the lowest total |
| **Delivery speed** to this customer | "Tomorrow" beats "in 5 days" |
| **Seller rating & cancellations** | Fewer bad experiences |
| **Fulfilled by the platform?** | The platform trusts its own warehouses more |
| **Stock** | No point winning without stock |

**Example:** for one pressure cooker, Seller A sells at ₹1,150 delivered in 4 days with a 3.9 rating;
Seller B sells at ₹1,180 from the platform's warehouse, delivered tomorrow, with a 4.6 rating. Seller B
usually wins the buy box despite the higher price. Other sellers appear under "Other sellers".

## Fulfilment options

| Option | Who stores & packs | Who delivers | Typical speed |
|---|---|---|---|
| **Seller-fulfilled** | Seller | Platform's courier picks up from the seller | 2–6 days |
| **Platform-fulfilled** (FBA, Flipkart's fulfilment) | Platform's warehouse; seller sends stock in bulk | Platform | Same day to 2 days |
| **Seller self-ship** | Seller | Seller's own courier | Varies |

Platform fulfilment costs the seller storage and handling fees, but wins more buy boxes and "Assured" /
"Prime" badges.

## Getting paid: a worked payout

Ramesh sells a kitchen appliance for **₹1,180** (₹1,000 + 18% GST) on a marketplace. The platform
collects the money from the customer and pays Ramesh later, minus its fees and some taxes it must
withhold.

| Line | Amount | Note |
|---|---|---|
| Customer paid | ₹1,180.00 | Price including GST |
| Commission (8% of ₹1,180) | − ₹94.40 | Category-dependent percentage |
| Fixed closing fee | − ₹20.00 | Per item |
| Shipping fee | − ₹60.00 | By weight and distance |
| GST on the platform's fees (18% of ₹174.40) | − ₹31.39 | Platform's services are taxable |
| TCS under GST (0.5% of net taxable value ₹1,000) | − ₹5.00 | Collected by the platform, deposited with the government in Ramesh's name |
| TDS under section 194-O (0.1% of ₹1,180) | − ₹1.18 | Income tax withheld, credited to Ramesh's PAN |
| **Payout to Ramesh** | **₹968.03** | |

!!! note "Illustrative fees; tax rates as of 2024–25"
    Commission and fees are made up. The TCS rate (0.5% under GST since July 2024) and the 194-O TDS rate
    (0.1% since October 2024) were the rates at the time of writing: check current rules before building.

Ramesh then owes ₹180 GST on the sale, but can claim the ₹5.00 TCS, and the ₹31.39 GST on fees as input
credit, so the deductions aren't all lost. The ₹1.18 TDS counts towards his income tax.

### When the money arrives

Payouts run on a **cycle** (e.g. weekly, or a set number of days after delivery). Money for an order is
held until the **return window** closes, because if the customer returns the item, the platform refunds
the customer and **reverses** the seller's payout. All of this is tracked in a **ledger**: every rupee in
and out is a row, and the seller's balance is the sum of the rows.

```mermaid
flowchart LR
  C[Customer pays ₹1,180] --> E[Platform escrow / nodal account]
  E -->|after the return window| S[Seller ₹968.03]
  E --> F[Platform fees ₹205.79]
  E --> T[Government: TCS ₹5, TDS ₹1.18]
```

(Check: 968.03 + 205.79 + 5.00 + 1.18 = 1,180.00.)

## Keeping sellers honest

- **Seller metrics:** cancellation rate, late shipment rate, return rate, rating. Breaching limits reduces
  visibility or suspends the account.
- **Counterfeit & restricted goods:** brand registries, banned-keyword checks, document checks.
- **Price gouging:** caps on price jumps for essentials during emergencies.

**In this playbook:** seller-service, settlement-service, and the wallet/ledger come after launch (growth
weeks). See [How many microservices](../start/how-many-microservices.md#full-scale-the-services-you-add-after-launch).
