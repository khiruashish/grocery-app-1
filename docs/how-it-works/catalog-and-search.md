# Catalog & Search

<div class="gp-banner" markdown>
The **catalog** is the platform's description of everything it can sell. **Search** is how a customer
finds the right item in it. If the catalog is messy, search is bad, and people leave.
</div>

## Product, SKU, listing: three words people mix up

| Term | Meaning | Example |
|---|---|---|
| **Product** | The thing, independent of size | "Aashirvaad whole wheat atta" |
| **SKU** (Stock Keeping Unit) | One sellable variant: a specific size or pack | "...atta, **5 kg** pack", barcode 890xxxxxxxxxx |
| **Listing / offer** (marketplace) | One seller's offer to sell that SKU, at their price, with their stock | "Seller *RK Traders* sells the 5 kg pack at ₹239, 40 in stock" |
| **Stock item** | How many units of a SKU are in a particular store | "Koramangala store: 12 of the 5 kg pack" |

```mermaid
erDiagram
  CATEGORY ||--o{ PRODUCT : contains
  BRAND ||--o{ PRODUCT : makes
  PRODUCT ||--|{ SKU : "comes in sizes"
  SKU ||--o{ LISTING : "offered by sellers (marketplace)"
  SKU ||--o{ STOCK_ITEM : "stocked in stores"
```

A grocery app (inventory model) usually has **one offer per SKU**: its own. Flipkart or Amazon can have
**dozens of sellers** offering the same SKU, and must pick which one to show first (the "buy box"; see
[Marketplace & sellers](marketplace-and-sellers.md#who-wins-the-sale-the-buy-box)).

## The category tree

Categories are a tree, usually 3 levels deep:

```text
Staples
├── Atta, Flours & Sooji
│   ├── Whole wheat atta        ← Priya's atta lives here
│   ├── Multigrain atta
│   └── Besan
├── Rice & Rice Products
└── Dals & Pulses
Dairy, Bread & Eggs
├── Milk
│   ├── Toned milk              ← her milk
│   └── Full cream milk
...
```

Each leaf category defines **which attributes** its products must have. Atta needs *weight*, *grain
type*, *organic yes/no*. Milk needs *volume*, *fat %*, *pouch or tetra pack*, *shelf life*. These
attributes power the **filters** on the left side of the search page.

## What a good product page needs

| Field | Why it matters |
|---|---|
| Name with brand, variant, and size | "Aashirvaad Whole Wheat Atta 5 kg" is searchable; "Atta" is not |
| 4–8 images on a white background | Customers can't touch the product; images do that job |
| MRP and selling price | Legally required in India (see [Pricing](pricing-tax-and-payments.md#mrp-the-legal-ceiling)) |
| Net quantity, ingredients, nutrition, allergens | Food labelling rules; customers filter by "veg" |
| Veg / non-veg mark, FSSAI licence number | Required for food |
| Country of origin, manufacturer details | Required for packaged goods sold online in India |
| Shelf life / "best before" guarantee | Matters most for groceries |
| Substitutes | Which SKU to offer if this one is out of stock |

## Loose and weighed items

Bananas, tomatoes, and onions aren't sold in exact units. The app sells "**1 kg (approx. 5–7 pieces)**"
for ₹49. The picker weighs what they pick: if it's 1.04 kg, the platform usually charges the listed price
anyway (simpler), or charges by actual weight and adjusts the payment within a set limit. Decide this
rule early, because it affects payments and invoices.

## How search works

When Priya types `atta`, roughly this happens in about 100 milliseconds:

```mermaid
flowchart LR
  Q["'atta'"] --> N[Normalise<br/>lowercase, fix typos:<br/>'aata' → 'atta']
  N --> E[Expand<br/>synonyms: 'gehun ka atta',<br/>'wheat flour']
  E --> M[Match<br/>find products in the index]
  M --> F[Filter<br/>only SKUs in stock at<br/>her store]
  F --> R[Rank<br/>relevance, sales, rating,<br/>margin, ads]
  R --> P[Show page 1]
```

1. **The index.** Products aren't searched in the main database. They're copied into a **search engine**
   (OpenSearch or Elasticsearch) built for fast text matching. Whenever a product, price, or stock level
   changes, an **event** updates the index within seconds.
2. **Typos and languages.** Indian users type "aata", "atta", "gehu atta", "आटा". The search engine uses
   fuzzy matching, a synonym list, and transliteration.
3. **Availability filter.** The results only include SKUs **in stock at her store**. Showing something she
   can't buy is worse than not showing it.
4. **Ranking.** Each result gets a score from text relevance, how often people who searched "atta" bought
   it, rating, and business factors (margin, stock to clear, paid placement). Sponsored results must be
   labelled "Ad".
5. **Autocomplete.** As she types `at`, suggestions appear from popular past searches ("atta 5 kg",
   "atta 10 kg").

!!! tip "Measure search"
    Track **zero-result searches** (add synonyms or stock those items), **search-to-cart rate**, and
    **position of the item clicked**. These three numbers show whether search is working.

## Recommendations

"Frequently bought together" (milk → bread, eggs), "Buy again" (her past orders), and "People also
bought" are the other ways customers find products. Start with simple rules (her past orders, top sellers
in her store), and add machine learning only after launch. See the growth phase.

**In this playbook:** catalog-service (Days 29–32), search (Days 68–70), recommendations (after launch).
