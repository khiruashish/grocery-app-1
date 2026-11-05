# Phase 3 · Database & API Design (Days 11–15)

<div class="gp-banner" markdown>
**Goal:** design the data and contracts for each service. **Output:**
[ERDs and conventions](../blueprint/database-design.md), OpenAPI specs, and
[event schemas](../blueprint/api-and-events.md). After this you can start coding with confidence.
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>11</span>

### Data ownership & conventions
- Fill in the **data ownership matrix**: every table belongs to exactly one service.
- Agree the conventions: UUID keys, money in paise, `TIMESTAMPTZ`, `version` column, the outbox table,
  snapshots in orders.
- Decide what goes in **Redis** (cart, sessions, OTP rate limits, live rider location) and what goes in
  **OpenSearch** (product search).

<div class="gp-done" markdown>**Done when:** `docs/design/data-conventions.md` is committed.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>12</span>

### ERDs: identity, catalog, serviceability, pricing
- Draw a Mermaid `erDiagram` for each of the four services.
- Write down the indexes you'll need, such as `product(slug)`, `sku(sku_code)`, and a GIST index on
  `service_zone.area`.
- Model GST: tax category per SKU, CGST/SGST vs IGST.

<div class="gp-done" markdown>**Done when:** the four ERDs are drawn, with a sample row for each
table.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>13</span>

### ERDs: inventory, cart, payment, order, checkout, delivery, notification
- Inventory: `on_hand`, `reserved`, the reservation TTL, the not-oversold `CHECK`.
- Payment: intent → attempts → refunds; store gateway webhook events raw for audit.
- Order: header + lines + status history; snapshot prices and address.
- Checkout: saga session + step log.

<div class="gp-done" markdown>**Done when:** all 11 MVP schemas are drawn and reviewed against the
Day 8 flows.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>14</span>

### OpenAPI contracts
- Write `openapi.yaml` for each MVP service using the [REST conventions](../blueprint/api-and-events.md#rest-conventions).
- Define the error responses (Problem Details) and the `Idempotency-Key` header.
- Start a **mock server** (Prism or WireMock) so frontend work can begin early.

<div class="gp-done" markdown>**Done when:** the specs lint cleanly (e.g. with Spectral) and the mock
server answers `GET /products`.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>15</span>

### Event schemas & design review 📐
- Write a JSON Schema (or Avro) for every event in the [MVP event list](../blueprint/api-and-events.md#mvp-event-list).
- Build an **event catalog** page: producer, consumers, and payload for each event.
- **Design review:** walk through every MVP user story and check that it's covered by an API, a table,
  or an event.

<div class="gp-done" markdown>**Done when:** 📐 **the design is frozen** (v1). From now on, changes go
through an ADR.</div>
</div>
