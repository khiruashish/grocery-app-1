# Week 42 · B2B & ads

<div class="gp-banner" markdown>
**Two new ways to earn.** Businesses (offices, cafés, small restaurants) buy in bulk with GST invoices and
credit terms. Sellers and brands pay for sponsored placements in search and on product pages.
</div>

| | |
|---|---|
| **Type** | Growth theme (extends MVP and new services) |
| **Service** | `identity-service`, `pricing-service`, `payment-service`, `promotion-service`, `search-service` |
| **Build** | Week 42 |
| **Owns** | nothing new; adds business accounts, quantity pricing, credit terms, and ads |
| **Database** | the owning services' databases (new migrations only) |
| **Depends on** | settlement (business invoices), wallet-ledger (credit balances), analytics (ad reporting) |
| **Jira epic** | `TH-b2b-ads` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| CUS-160 | Business account with a GSTIN, and GST input-credit invoices | Given a customer adds a verified GSTIN, when they order as the business, then the invoice carries the business name and GSTIN so they can claim input tax credit |
| CUS-161 | Bulk orders with quantity pricing | Given quantity slabs for a SKU (1–9, 10–49, 50+), when a business orders 60, then the 50+ price applies and the per-SKU limit for consumers doesn't |
| CUS-162 | Credit terms / pay by invoice | Given an approved business with a ₹50,000 limit and 15-day terms, when they choose "pay by invoice", then the order is placed without upfront payment, the limit is reduced, and reminders go out before the due date |
| SEL-015 | Sponsored products / ads | Given a seller's campaign with a daily budget and a bid, when a matching search runs, then the product can appear in a labelled "Ad" slot, ranked by relevance × bid, and clicks are charged against the budget |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### Business accounts
- identity: `business_profile` (legal name, GSTIN verified by API, billing address); a user can switch between personal and business.
- Invoices use the business GSTIN (settlement's invoice generator reads it).

**Features:** CUS-160

<div class="gp-done" markdown>**Done when:** a business order's invoice shows the business name and GSTIN.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Quantity pricing
- pricing: `quantity_slab` per SKU and channel (B2B); quote picks the slab; B2B carts get higher per-SKU limits.

**Features:** CUS-161

<div class="gp-done" markdown>**Done when:** 60 units price at the 50+ slab in the quote, and a consumer account still can't buy 60.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Credit terms
- payment: a `PAY_BY_INVOICE` method for approved businesses; credit limit and due dates in the ledger; reminders; block new orders when overdue.

**Features:** CUS-162

<div class="gp-done" markdown>**Done when:** an order on credit reduces the available limit, and an overdue account can't place another credit order.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Sponsored products
- promotion: ad campaigns (budget, bid, keywords or categories); search adds labelled ad slots ranked by relevance × bid.
- Charge per click from the seller's ledger account; stop when the daily budget runs out.

**Features:** SEL-015

<div class="gp-done" markdown>**Done when:** an ad stops showing once its daily budget is spent, and every ad slot is labelled "Ad".</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Screens & release
- Business account switch and credit statement in web and app; seller-portal ad campaign screens with reports.
- Pilot with 10 businesses and 5 advertisers behind flags.

<div class="gp-done" markdown>**Done when:** pilot businesses order on credit and pilot advertisers see clicks and spend that match their ledger.</div>
</div>

## Jira

Epic `TH-b2b-ads` · one story per feature · stories `TH-b2b-ads-T1` … `T5` with sub-tasks. Labels: `growth`,
`svc-identity`, `svc-pricing`, `svc-payment`, `svc-promotion`, `week-42`, `sprint-21`.
