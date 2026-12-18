# Weeks 28–29 · seller-service

<div class="gp-banner" markdown>
**This is where the marketplace starts.** Sellers register, pass KYC, accept an agreement, list products
against catalog SKUs, manage price and stock, ship orders, and track their performance in their own
portal. Two weeks: onboarding and listing first, then the seller portal.
</div>

| | |
|---|---|
| **Type** | New domain service |
| **Service** | `seller-service` |
| **Build** | Weeks 28–29 |
| **Owns** | sellers, KYC records, agreements, commission plans, offers (seller × SKU), seller users |
| **Database** | PostgreSQL `seller` + S3 (documents) |
| **Depends on** | catalog (SKUs), pricing (offer prices), inventory (offer stock), order (split shipments), identity (seller logins) |
| **Jira epic** | `SVC-seller` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| SEL-001 | Seller registration | Given a business owner, when they sign up with mobile OTP, business name, and pickup address, then a seller in status DRAFT is created and they can continue to KYC |
| SEL-002 | KYC: PAN, GSTIN, bank-account check, FSSAI licence | Given a seller in DRAFT, when they submit PAN, GSTIN, bank account, and (for food) FSSAI, then each is verified through an API (bank by penny drop) and failures say exactly what to fix |
| SEL-003 | Seller agreement and commission plan | Given a verified seller, when they accept the agreement, then the version accepted, time, and IP are stored and a commission plan by category is attached |
| ADM-015 | Seller approval and management | Given a seller awaiting approval, when an admin reviews their KYC, then they can approve, reject with a reason, or suspend later; every action is audit-logged |
| SEL-005 | List products by mapping to a catalog SKU, or request a new product | Given an approved seller, when they search the catalog by barcode or name, then they can add an offer to an existing SKU, or request a new product that goes to catalog QC |
| CUS-089 | Split shipments for multi-seller orders | Given a cart with items from 2 sellers, when the order is placed, then it has one order and 2 shipments, each with its own status and tracking |
| SEL-004 | Dashboard: sales, orders, ratings | Given a seller, when they open the dashboard, then they see today's and this month's sales, open orders, and rating, updated within 5 minutes |
| SEL-006 | Bulk listing by CSV/Excel | Given a CSV of 500 offers, when the seller uploads it, then valid rows are created, and invalid rows come back in an error file with the reason per row |
| SEL-007 | Price management and bulk price update | Given offers, when the seller changes prices (one or by file), then prices above MRP are rejected and new prices are live within a minute |
| SEL-008 | Stock updates and an inventory sync API | Given a seller with their own inventory software, when it calls the stock API with an API key, then offer stock updates and stays idempotent per request id |
| SEL-009 | Order management: accept, mark ready to ship | Given a new shipment, when the seller accepts it and marks it ready, then a pickup is scheduled; shipments not accepted within the SLA are auto-cancelled |
| SEL-010 | Handle returns | Given a return for the seller's item, when it reaches them, then they can accept it or raise a dispute with photos within 48 hours |
| SEL-014 | Seller performance: fill rate, cancellations, ratings | Given 30 days of orders, when the seller opens performance, then they see fill rate, cancellation rate, late shipments, and rating against the platform's limits |
| SEL-016 | Seller support tickets | Given a seller problem, when they raise a ticket from the portal, then it reaches the seller-support queue with their seller id |
| SEL-017 | Multiple users per seller, with roles | Given a seller owner, when they invite a user as "Catalog" or "Orders", then that user can only see and change what the role allows |

## Data model

```sql title="seller: V1__init.sql"
CREATE TABLE seller (id UUID PRIMARY KEY, legal_name TEXT NOT NULL, display_name TEXT NOT NULL,
  status TEXT NOT NULL,          -- DRAFT, KYC_PENDING, AWAITING_APPROVAL, ACTIVE, SUSPENDED, REJECTED
  pan TEXT, gstin TEXT, fssai TEXT, pickup_address JSONB NOT NULL, commission_plan_id UUID,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(), updated_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE kyc_check (id UUID PRIMARY KEY, seller_id UUID REFERENCES seller(id), kind TEXT NOT NULL,   -- PAN, GSTIN, BANK, FSSAI
  status TEXT NOT NULL, provider_ref TEXT, failure_reason TEXT, checked_at TIMESTAMPTZ);
CREATE TABLE agreement_acceptance (seller_id UUID REFERENCES seller(id), version TEXT NOT NULL,
  accepted_at TIMESTAMPTZ NOT NULL, ip INET NOT NULL, PRIMARY KEY (seller_id, version));
CREATE TABLE commission_plan (id UUID PRIMARY KEY, name TEXT NOT NULL, rates JSONB NOT NULL);   -- {"category-id": 800} = 8.00%
CREATE TABLE offer (id UUID PRIMARY KEY, seller_id UUID NOT NULL REFERENCES seller(id), sku_id UUID NOT NULL,
  seller_sku TEXT, price_paise BIGINT NOT NULL, mrp_paise BIGINT NOT NULL, stock INT NOT NULL CHECK (stock >= 0),
  status TEXT NOT NULL, version BIGINT NOT NULL DEFAULT 0, UNIQUE (seller_id, sku_id),
  CONSTRAINT chk_price_le_mrp CHECK (price_paise <= mrp_paise));
CREATE TABLE seller_user (seller_id UUID REFERENCES seller(id), user_id UUID NOT NULL, role TEXT NOT NULL,
  PRIMARY KEY (seller_id, user_id));
```

## API

| Method & path | Caller | Purpose |
|---|---|---|
| `POST /api/v1/sellers` · `/sellers/me/kyc` · `/sellers/me/agreement` | seller portal | Register, KYC, accept agreement |
| `GET /api/v1/admin/sellers?status=` · `POST …/{id}/approve` | admin console | Approval and management |
| `GET /api/v1/sellers/me/catalog/search?q=` · `POST /sellers/me/offers` | seller portal | Find a SKU and add an offer |
| `POST /api/v1/sellers/me/offers/bulk` | seller portal | CSV/Excel upload, async with an error file |
| `PUT /api/v1/sellers/me/offers/{id}/price` · `/stock` | portal, seller API | Price and stock |
| `GET /api/v1/sellers/me/shipments` · `POST …/{id}/accept` · `/ready` | seller portal | Order management |
| `GET /api/v1/sellers/me/dashboard` · `/performance` | seller portal | Dashboard and metrics |

## Events

| Direction | Event | Why |
|---|---|---|
| Publishes | `seller.offer.updated` | Search and the buy-box pick up price and stock changes |
| Publishes | `seller.seller.approved` / `suspended` | Catalog hides offers of suspended sellers |
| Consumes | `order.shipment.created` | New shipment in the seller's queue |
| Consumes | `returns.return.approved` | Return in the seller's queue |
| Consumes | `review.rating.summary-changed` | Seller rating for performance |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### Schema & registration
- Migration above; seller status state machine with allowed transitions as a sealed type.
- Registration with mobile OTP through identity; the seller owner gets the `SELLER_OWNER` role.

**Features:** SEL-001

<div class="gp-done" markdown>**Done when:** a new business can register and lands in DRAFT, and illegal status jumps throw a 409.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### KYC & agreement
- KYC adapters behind a `KycVerifier` port: PAN, GSTIN, penny-drop bank check, FSSAI; documents to S3.
- Agreement versions stored; acceptance records version, time, and IP; commission plan by category.

**Features:** SEL-002, SEL-003

<div class="gp-done" markdown>**Done when:** a sandbox seller passes all four checks and accepts the agreement, and a wrong IFSC returns a clear error.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Admin approval & offers
- Admin queue: approve, reject with a reason, suspend; audit log.
- Offer creation by mapping to a catalog SKU (barcode or search), or a "new product request" to catalog QC.

**Features:** ADM-015, SEL-005

<div class="gp-done" markdown>**Done when:** an approved seller adds an offer to an existing SKU and it shows under "Other sellers" on the product page.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Multi-seller orders: split shipments
- Order gets `shipment` rows (one per seller and fulfilment node); checkout reserves per seller.
- Publish `order.shipment.created`; each shipment has its own status and tracking.

**Features:** CUS-089

<div class="gp-done" markdown>**Done when:** an order with items from 2 sellers creates 2 shipments, and cancelling one doesn't cancel the other.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Portal: price, stock & bulk upload
- Angular seller portal shell (separate app in the web workspace) with the `seller` theme.
- Price and stock screens; bulk CSV/Excel upload processed async with an error file; stock sync API with API keys.

**Features:** SEL-006, SEL-007, SEL-008

<div class="gp-done" markdown>**Done when:** a 500-row file loads with a correct error file for bad rows, and a price above MRP is rejected.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>6</span>

### Portal: orders & returns
- Shipment queue: accept, print label, mark ready to ship; auto-cancel after the acceptance SLA.
- Returns queue: accept or dispute with photos.

**Features:** SEL-009, SEL-010

<div class="gp-done" markdown>**Done when:** a shipment not accepted in time is auto-cancelled and the customer is refunded for that shipment only.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>7</span>

### Portal: dashboard, performance, users & support
- Dashboard and performance from a read model fed by order, returns, and review events.
- Seller users with roles (Owner, Catalog, Orders, Finance); seller support tickets through support-service.

**Features:** SEL-004, SEL-014, SEL-016, SEL-017

<div class="gp-done" markdown>**Done when:** a "Catalog" user can edit offers but gets 403 on shipments, and the dashboard matches the orders table.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>8</span>

### Buy-box & release
- Buy-box score per SKU from price, delivery promise, seller rating, and stock; recomputed on `seller.offer.updated`.
- Pilot with 5 sellers behind the `marketplace` flag; watch cancellations daily.

<div class="gp-done" markdown>**Done when:** with 2 offers on one SKU, the product page shows the higher-scoring seller and the other under "Other sellers".</div>
</div>

## Key code

```java title="domain/BuyBox.java"
static double score(Offer o, Promise p, SellerStats s) {
    if (o.stock() == 0 || s.suspended()) return 0;
    double price = 1.0 / o.pricePaise();                    // cheaper is better
    double speed = 1.0 / Math.max(1, p.hours());            // sooner is better
    return 0.5 * normalise(price) + 0.3 * normalise(speed) + 0.2 * s.rating() / 5.0;
}
```

## Jira

Epic `SVC-seller` · one story per feature · stories `SVC-seller-T1` … `T8` with sub-tasks. Labels:
`growth`, `svc-seller`, `week-28`, `sprint-14`.
