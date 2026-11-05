# Solution · Phase 3 · Database & API Design (Days 11–15)

<div class="gp-banner" markdown>
The output is Flyway-ready SQL drafts, OpenAPI files, and event JSON Schemas, all in Git. The services you
build from Day 26 start from these files.
</div>

## Day 11 · Data ownership & conventions

**Features:** platform / enabling work (no catalog feature)

**Steps**

1. Copy the conventions and ownership matrix from the [database blueprint](../blueprint/database-design.md).
2. Decide the ID strategy: UUID v7 generated in Java (time-ordered, so B-tree indexes stay compact).

```java title="platform-core: Ids.java"
public final class Ids {
    private Ids() {}
    /** Time-ordered UUID v7 (RFC 9562). */
    public static UUID newId() {
        long ms = System.currentTimeMillis();
        long rand = ThreadLocalRandom.current().nextLong();
        long msb = (ms << 16) | 0x7000L | (rand & 0x0FFFL);        // 48-bit time | version 7 | 12 random bits
        long lsb = (ThreadLocalRandom.current().nextLong() & 0x3FFFFFFFFFFFFFFFL) | 0x8000000000000000L; // variant
        return new UUID(msb, lsb);
    }
}
```

!!! success "Verify"
    `docs/design/data-conventions.md` is committed.

## Day 12 · ERDs: identity, catalog, serviceability, pricing

**Features:** platform / enabling work (no catalog feature)

Draft each schema as SQL straight away. On Day 26+ the draft becomes `V1__init.sql`.

```sql title="drafts/serviceability.sql"
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE TABLE dark_store (
  id UUID PRIMARY KEY, code TEXT UNIQUE NOT NULL, name TEXT NOT NULL,
  location geography(Point, 4326) NOT NULL,
  opens_at TIME NOT NULL, closes_at TIME NOT NULL, active BOOLEAN NOT NULL DEFAULT true
);
CREATE TABLE service_zone (
  id UUID PRIMARY KEY, store_id UUID NOT NULL REFERENCES dark_store(id),
  mode TEXT NOT NULL CHECK (mode IN ('INSTANT','SLOTTED')),
  area geometry(Polygon, 4326) NOT NULL, eta_minutes INT NOT NULL
);
CREATE INDEX ix_zone_area ON service_zone USING GIST (area);
```

```sql title="drafts/pricing.sql"
CREATE TABLE tax_category (code TEXT PRIMARY KEY, hsn TEXT NOT NULL, gst_rate_bp INT NOT NULL); -- 500 = 5.00%
CREATE TABLE price (
  sku_id UUID NOT NULL, store_id UUID NOT NULL,
  mrp_paise BIGINT NOT NULL CHECK (mrp_paise > 0),
  selling_paise BIGINT NOT NULL CHECK (selling_paise > 0 AND selling_paise <= mrp_paise),
  valid_from TIMESTAMPTZ NOT NULL DEFAULT now(), valid_to TIMESTAMPTZ,
  PRIMARY KEY (sku_id, store_id, valid_from)
);
```

!!! success "Verify"
    The drafts run cleanly: `psql -f drafts/serviceability.sql` on a local PostGIS container.

## Day 13 · ERDs: inventory, cart, payment, order, checkout, delivery, notification

**Features:** platform / enabling work (no catalog feature)

```sql title="drafts/payment.sql"
CREATE TABLE payment_intent (
  id UUID PRIMARY KEY, checkout_id UUID UNIQUE NOT NULL,
  amount_paise BIGINT NOT NULL, currency CHAR(3) NOT NULL DEFAULT 'INR',
  method TEXT NOT NULL, status TEXT NOT NULL,         -- CREATED, PENDING, SUCCEEDED, FAILED, REFUNDED
  gateway TEXT NOT NULL, gateway_order_id TEXT UNIQUE,
  version BIGINT NOT NULL DEFAULT 0, created_at TIMESTAMPTZ NOT NULL DEFAULT now(), updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE webhook_event (
  id TEXT PRIMARY KEY,                 -- gateway's event id → natural dedupe
  gateway TEXT NOT NULL, payload JSONB NOT NULL, received_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

!!! success "Verify"
    Walk through the Day 8 checkout flow and point to the row each step writes.

## Day 14 · OpenAPI contracts

**Features:** platform / enabling work (no catalog feature)

```yaml title="contracts/inventory.openapi.yaml (excerpt)"
openapi: 3.1.0
info: { title: inventory-service, version: 1.0.0 }
paths:
  /api/v1/reservations:
    post:
      operationId: reserve
      parameters:
        - { name: Idempotency-Key, in: header, required: true, schema: { type: string } }
      requestBody:
        content:
          application/json:
            schema:
              type: object
              required: [checkoutId, storeId, lines]
              properties:
                checkoutId: { type: string, format: uuid }
                storeId: { type: string, format: uuid }
                lines: { type: array, items: { $ref: '#/components/schemas/Line' } }
      responses:
        '201': { description: Reserved }
        '409': { description: Not enough stock, content: { application/problem+json: {} } }
components:
  schemas:
    Line: { type: object, required: [skuId, qty], properties: { skuId: { type: string, format: uuid }, qty: { type: integer, minimum: 1 } } }
```

```bash
npx @stoplight/spectral-cli lint contracts/*.yaml
```

```bash
npx @stoplight/prism-cli mock contracts/catalog.openapi.yaml -p 4010
```

!!! success "Verify"
    `curl localhost:4010/api/v1/products` returns mock data.

## Day 15 · Event schemas & design review

**Features:** platform / enabling work (no catalog feature)

```json title="contracts/events/order.placed.v1.schema.json"
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "grocery.order.order.placed.v1",
  "type": "object",
  "required": ["eventId", "occurredAt", "orderId", "userId", "storeId", "totalPaise", "lines"],
  "properties": {
    "eventId": { "type": "string", "format": "uuid" },
    "occurredAt": { "type": "string", "format": "date-time" },
    "orderId": { "type": "string", "format": "uuid" },
    "userId": { "type": "string", "format": "uuid" },
    "storeId": { "type": "string", "format": "uuid" },
    "totalPaise": { "type": "integer", "minimum": 0 },
    "lines": { "type": "array", "items": { "type": "object", "required": ["skuId", "qty"],
      "properties": { "skuId": { "type": "string" }, "qty": { "type": "integer" } } } }
  }
}
```

!!! success "Verify"
    📐 Every MVP story in Jira links to an API, a table, or an event. Tag the repo `design-v1`.
