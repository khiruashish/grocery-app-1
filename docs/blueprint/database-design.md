# Database Design

<div class="gp-banner" markdown>
The output of **Days 11–13**. The key rule: **one database (or schema) per service**. A service never reads
another service's tables. It calls that service's API or listens to its events.
</div>

## Conventions (decide once, use everywhere)

| Topic | Rule |
|---|---|
| Primary keys | `UUID` (v7 is time-ordered and index-friendly) |
| Money | `BIGINT` in **paise**, with a `currency CHAR(3)` column when needed. Never `FLOAT`/`DOUBLE`. |
| Timestamps | `TIMESTAMPTZ`, stored in UTC; every table has `created_at`, `updated_at` |
| Optimistic locking | `version BIGINT` on mutable aggregates |
| Cross-service refs | Store the **id only** (e.g. `product_id`), with no foreign key across services |
| Migrations | **Flyway** `V1__init.sql`, `V2__...`; never edit an applied migration |
| Events | An `outbox_event` table in every service that publishes events |
| Soft delete | Only where the business needs history (products, addresses) |

## Data ownership matrix (MVP)

| Service | Tables |
|---|---|
| identity | `app_user`, `role`, `user_role`, `address`, `otp_challenge` |
| catalog | `category`, `brand`, `product`, `sku`, `product_image`, `outbox_event` |
| serviceability | `dark_store`, `service_zone` (PostGIS polygon), `delivery_slot`, `slot_capacity` |
| pricing | `price`, `tax_category`, `sku_tax`, `fee_rule` |
| inventory | `stock_item`, `reservation`, `reservation_line`, `stock_movement`, `outbox_event` |
| cart | Redis hash `cart:{userId}` + `saved_item` table |
| payment | `payment_intent`, `payment_attempt`, `refund`, `webhook_event`, `outbox_event` |
| order | `customer_order`, `order_line`, `order_status_history`, `outbox_event` |
| checkout-orchestrator | `checkout_session`, `saga_step`, `outbox_event` |
| delivery | `rider`, `delivery_task`, `rider_location` (Redis for live), `outbox_event` |
| notification | `template`, `notification`, `device_token` |

## Catalog ER diagram

```mermaid
erDiagram
  CATEGORY ||--o{ CATEGORY : "parent of"
  CATEGORY ||--o{ PRODUCT : contains
  BRAND ||--o{ PRODUCT : makes
  PRODUCT ||--|{ SKU : "has pack sizes"
  PRODUCT ||--o{ PRODUCT_IMAGE : shows
  SKU {
    uuid id PK
    uuid product_id FK
    string sku_code UK
    string pack_size "e.g. 1 kg, 500 ml"
    bigint mrp_paise
    string barcode
    boolean active
  }
  PRODUCT {
    uuid id PK
    uuid category_id FK
    uuid brand_id FK
    string name
    string slug UK
    jsonb attributes "veg, organic, shelf life"
  }
```

## Inventory & order ER diagram

```mermaid
erDiagram
  STOCK_ITEM ||--o{ STOCK_MOVEMENT : records
  RESERVATION ||--|{ RESERVATION_LINE : holds
  STOCK_ITEM {
    uuid id PK
    uuid store_id "ref → serviceability"
    uuid sku_id "ref → catalog"
    int on_hand
    int reserved
    bigint version
  }
  RESERVATION {
    uuid id PK
    uuid checkout_id
    string status "HELD, CONFIRMED, RELEASED, EXPIRED"
    timestamptz expires_at
  }
  CUSTOMER_ORDER ||--|{ ORDER_LINE : contains
  CUSTOMER_ORDER ||--o{ ORDER_STATUS_HISTORY : tracks
  CUSTOMER_ORDER {
    uuid id PK
    string order_number UK
    uuid user_id
    uuid store_id
    string status
    bigint total_paise
    jsonb delivery_address "snapshot, not a reference"
  }
  ORDER_LINE {
    uuid id PK
    uuid sku_id
    string name_snapshot
    int quantity
    bigint unit_price_paise
    bigint tax_paise
  }
```

!!! info "Snapshot, don't reference"
    An order stores a **copy** of the product name, price, and address at the time it was placed. If
    the price changes tomorrow, yesterday's invoice must not change.

## A first Flyway migration (inventory)

```sql
-- V1__init.sql
CREATE TABLE stock_item (
    id          UUID PRIMARY KEY,
    store_id    UUID        NOT NULL,
    sku_id      UUID        NOT NULL,
    on_hand     INT         NOT NULL CHECK (on_hand >= 0),
    reserved    INT         NOT NULL DEFAULT 0 CHECK (reserved >= 0),
    version     BIGINT      NOT NULL DEFAULT 0,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_stock UNIQUE (store_id, sku_id),
    CONSTRAINT chk_not_oversold CHECK (reserved <= on_hand)
);

CREATE TABLE outbox_event (
    id             UUID PRIMARY KEY,
    aggregate_type TEXT        NOT NULL,
    aggregate_id   UUID        NOT NULL,
    event_type     TEXT        NOT NULL,
    payload        JSONB       NOT NULL,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    published_at   TIMESTAMPTZ
);
CREATE INDEX ix_outbox_unpublished ON outbox_event (created_at) WHERE published_at IS NULL;
```

The `chk_not_oversold` constraint is a **backstop**: even if the application has a bug, the database
refuses to oversell.
