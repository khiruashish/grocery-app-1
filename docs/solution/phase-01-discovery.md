# Solution · Phase 1 · Discovery (Days 1–5)

<div class="gp-banner" markdown>
No code this week. The "solution" is a set of **documents in Git** and a **Jira backlog**. Below are the exact
files to create, with starter content.
</div>

## Day 1 · Vision, business model & competitor study

**Features:** platform / enabling work (no catalog feature)

**Steps**

1. Create the GitHub repo `grocery-app` (or use this one), clone it, and add `docs/`.
2. Create the Jira project: [Jira → Setup](../jira/index.md#day-1-setup-30-minutes).
3. Write `docs/vision.md` from the template below.
4. Install 3–4 competitor apps. Screenshot every step of one full order into `docs/research/<app>/`.
5. Make your first commit.

```markdown title="docs/vision.md"
# Vision
**For** busy families in <city> **who** want daily groceries without a market trip,
**<AppName>** is a grocery delivery app **that** delivers in 20 minutes from nearby dark stores.
**Unlike** <competitor>, we **<differentiator: fresher produce / lower prices / local brands>**.

## Business model
- Inventory-led (we own stock) at launch → marketplace (sellers) from Week 28
- Revenue: product margin 15–25%, delivery fee below ₹199 cart, ads later

## Launch scope
- City: <city>, pincodes: <list>, 1 dark store, 1,000–2,000 SKUs, 7am–11pm

## Success metrics (first 90 days)
- 100 orders/day, < 25 min average delivery, < 2% cancellations, 4.3★ app rating
```

```bash
git init && git add docs && git commit -m "docs: vision and competitor research"
```

```bash
git remote add origin git@github.com:<you>/grocery-app.git && git push -u origin main
```

!!! success "Verify"
    Can you explain the business in two sentences without reading the document?

## Day 2 · Personas & the customer journey

**Features:** platform / enabling work (no catalog feature)

**Steps**

1. Copy the persona table from the [catalog](../blueprint/functionality.md#personas) into `docs/personas.md`.
2. Draw the journey as a Mermaid diagram (below).
3. Under each step, list the features. Go through the CUS section of the catalog and keep, cut, or add.

```mermaid
journey
  title Customer: first order
  section Discover
    Install & allow location: 4: Customer
    See ETA and home: 5: Customer
  section Shop
    Search "milk": 5: Customer
    Add to cart: 5: Customer
  section Buy
    Choose slot & pay by UPI: 3: Customer
  section Receive
    Track rider: 4: Customer
    Give OTP, get items: 5: Customer
```

!!! success "Verify"
    Every journey step has at least one `CUS-xxx` feature, and no feature is unmapped.

## Day 3 · Seller, rider, ops & admin features

**Features:** platform / enabling work (no catalog feature)

**Steps**

1. Repeat Day 2 for the rider, ops, and admin journeys.
2. Write `docs/business-rules.md`. Every rule gets an ID, because it becomes a unit test later.

```markdown title="docs/business-rules.md"
| ID | Rule | Owner service |
|---|---|---|
| BR-01 | Max 5 units per SKU per order; max 50 lines per cart | cart |
| BR-02 | Minimum order value ₹99; free delivery at ≥ ₹199, else ₹25 | pricing |
| BR-03 | Small-cart fee ₹15 below ₹99 (when allowed) | pricing |
| BR-04 | COD allowed only for orders ≤ ₹2,000 and accounts with ≥ 1 delivered order | payment |
| BR-05 | Customer can cancel until status = PACKING | order |
| BR-06 | A checkout with no payment after 10 minutes is cancelled and its stock and slot are released (inventory also expires holds after 15 minutes, as a backstop) | checkout-orchestrator |
| BR-07 | Rider must enter the 4-digit customer OTP to mark DELIVERED | delivery |
| BR-08 | Prices shown include GST; invoice shows CGST/SGST split | pricing |
| BR-09 | OTP: 3 sends per 10 min, 5 wrong attempts → 30 min lock | identity |
```

!!! success "Verify"
    Each persona has a feature list, and there are at least 10 business rules.

## Day 4 · MVP scope & non-functional requirements

**Features:** platform / enabling work (no catalog feature)

**Steps**

1. Tag every feature in the catalog **MVP** or **Later**. Rule: *if launch day works without it, it's Later.*
2. Fill in the NFR table with numbers.
3. Do a back-of-envelope capacity estimate (below). It drives Day 10 and Day 94.

```text
Orders/day 10,000 → peak hour (7–9pm) ≈ 20% → 2,000/h ≈ 0.6 orders/s
Browse:order ratio ≈ 50:1 → ~30 browse req/s, ×3 headroom → design for 100 req/s
Catalog: 50k SKUs × 3 images × 200 KB ≈ 30 GB on S3 (CDN cached)
Orders table: 10k/day × 365 ≈ 3.6M rows/yr → one PostgreSQL instance is plenty
Live rider location: 300 riders × 1 msg/5 s = 60 msg/s → Redis GEO, no problem
```

!!! success "Verify"
    The MVP fits on one page, and every NFR has a number you can test on Day 94.

## Day 5 · Backlog, wireframes & review

**Features:** platform / enabling work (no catalog feature)

**Steps**

1. Write one story per MVP feature with the [feature spec template](../toolkit/feature-spec.md).
2. **Import the backlog into Jira** using the [CSV](../jira/import.md). It already contains every day of this
   plan and every catalog feature, so edit it instead of starting from nothing.
3. Draw wireframes for the 10 key screens and export them to `docs/wireframes/`.
4. Review: cut anything you're unsure about.

```text
Story: CUS-020 Check serviceability
As a new customer, I want to know if you deliver to my location, so that I don't waste time browsing.
AC1 Given a location inside a zone, Then I see the store's ETA and the catalog.
AC2 Given a location outside every zone, Then I see "Not serviceable yet" and a waitlist button (Later).
AC3 Given GPS permission is denied, Then I can type a pincode instead.
```

!!! success "Verify"
    📋 Jira has epics for all 10 phases, stories for all MVP features, and Sprint 1 is planned.
