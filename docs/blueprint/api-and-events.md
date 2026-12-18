# API & Event Design

<div class="gp-banner" markdown>
The output of **Days 14–15**. Write the **OpenAPI** spec and the **event schemas** before you build. The web
and mobile developers can then work against mocks while the backend is being built.
</div>

## REST conventions

| Rule | Example |
|---|---|
| Plural nouns, versioned | `GET /api/v1/products?categoryId=…&page=0&size=20` |
| Sub-resources for ownership | `POST /api/v1/users/me/addresses` |
| Actions as sub-resources | `POST /api/v1/orders/{id}/cancel` |
| `Idempotency-Key` header on every POST that changes state | Checkout, payment, cancel |
| Money as an integer in paise plus a currency | `{"amount": 4950, "currency": "INR"}` = ₹49.50 |
| Times as ISO-8601 UTC | `2026-11-05T10:15:00Z` |
| Pagination | `page`, `size`, response has `totalElements` |

## Error format: RFC 9457 Problem Details

```json
{
  "type": "https://grocery.example/problems/out-of-stock",
  "title": "Item out of stock",
  "status": 409,
  "detail": "Only 2 units of 'Amul Taaza 1L' are available at your store",
  "instance": "/api/v1/checkouts/7f9c…",
  "skuId": "0193…",
  "available": 2
}
```

Spring Boot supports this out of the box with `ProblemDetail`.

## MVP endpoints (starter list)

| Service | Endpoints |
|---|---|
| identity | `POST /auth/otp`, `POST /auth/otp/verify`, `GET/PUT /users/me`, `CRUD /users/me/addresses` |
| serviceability | `GET /serviceability?lat=&lng=` → store + delivery modes, `GET /slots?storeId=` |
| catalog | `GET /categories`, `GET /products`, `GET /products/{slug}`, admin `POST/PUT /products` |
| search | `GET /search?q=&filters=`, `GET /search/suggest?q=` |
| pricing | `POST /prices/quote` (cart → breakdown) |
| inventory | `GET /availability?storeId=&skuIds=`, internal `POST /reservations` |
| cart | `GET /cart`, `PUT /cart/items/{skuId}`, `DELETE /cart/items/{skuId}` |
| checkout | `POST /checkouts`, `GET /checkouts/{id}` |
| payment | `POST /payments/intents`, `POST /payments/webhooks/{gateway}` |
| order | `GET /orders`, `GET /orders/{id}`, `POST /orders/{id}/cancel` |
| delivery | rider `POST /tasks/{id}/accept`, `POST /tasks/{id}/deliver`, WebSocket `/track/{orderId}` |

## Event naming

One name, three places:

| Where | Format | Example |
|---|---|---|
| `eventType` field / `outbox_event.event_type` | `<context>.<aggregate>.<event>` | `order.order.placed` |
| Kafka topic | `grocery.` + eventType + `.v<version>` | `grocery.order.order.placed.v1` |
| Prose in this playbook | `<aggregate>.<event>` when the context is obvious | `order.placed` |

The outbox relay builds the topic from `event_type`, so code always uses the full eventType, never the
short prose form.

Every event has the same envelope:

```json
{
  "eventId": "uuid", "eventType": "order.order.placed", "version": 1,
  "occurredAt": "2026-11-05T10:15:00Z", "aggregateId": "order-uuid",
  "correlationId": "checkout-uuid",
  "payload": { "...": "..." }
}
```

## MVP event list

| Event | Producer | Consumers |
|---|---|---|
| `identity.user.registered` | identity | notification |
| `catalog.product.published` / `updated` | catalog | search, pricing |
| `inventory.availability.changed` | inventory | search, catalog |
| `payment.payment.succeeded` / `failed` | payment | checkout-orchestrator |
| `order.order.placed` | order | delivery, notification |
| `order.order.cancelled` | order | inventory, payment (refund), notification |
| `delivery.task.assigned` / `picked-up` / `delivered` | delivery | order, notification |

!!! warning "Consumers must be idempotent"
    Kafka delivers **at least once**. Store processed `eventId`s (or use natural idempotency) so that
    handling the same event twice is harmless.
