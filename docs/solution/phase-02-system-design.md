# Solution · Phase 2 · System Design (Days 6–10)

<div class="gp-banner" markdown>
The output is `docs/design/` (Mermaid diagrams + `services.md`) and `docs/adr/`. The finished versions are in the
[System Design blueprint](../blueprint/system-design.md). Below is how to *produce* them yourself.
</div>

## Day 6 · Domain model: event storming

**Features:** platform / enabling work (no catalog feature)

**Steps**

1. In Miro or Excalidraw: orange sticky = **event** (past tense), blue = **command**, yellow = **actor**,
   pink = **problem / question**.
2. Walk the customer journey left to right and write every event. Then do the same for rider and ops.
3. Group events that change the same data. Each group is a bounded context.

```text
ACTOR       COMMAND              EVENT                    CONTEXT
Customer    RequestOtp           OtpSent                  identity
Customer    VerifyOtp            CustomerLoggedIn         identity
Customer    SetLocation          StoreResolved            serviceability
Admin       PublishProduct       ProductPublished         catalog
Customer    AddToCart            ItemAddedToCart          cart
Customer    PlaceOrder           CheckoutStarted          checkout
System      ReserveStock         StockReserved            inventory
Gateway     (webhook)            PaymentSucceeded         payment
System      CreateOrder          OrderPlaced              order
Ops         MarkPacked           OrderReadyForPickup      order
System      AssignRider          RiderAssigned            delivery
Rider       ConfirmDelivery      OrderDelivered           delivery
```

!!! success "Verify"
    A photo of the board is in `docs/design/event-storming.png`, and you have 10–14 contexts.

## Day 7 · Service boundaries & C4 diagrams

**Features:** platform / enabling work (no catalog feature)

**Steps**

1. For each context, write a **service card** in `docs/design/services.md`.
2. Copy the C4 Mermaid diagrams from the blueprint and adapt them.

```markdown title="docs/design/services.md (one card per service)"
## inventory-service
- **Owns:** stock per store × SKU, reservations, stock movements
- **APIs:** GET /availability · POST /reservations · POST /reservations/{id}/confirm|release
- **Publishes:** inventory.availability.changed
- **Consumes:** order.cancelled (stock is confirmed by checkout's synchronous call, not by `order.placed`)
- **Never:** knows prices, product names, or customers
- **DB:** PostgreSQL `inventory` · **Style:** Spring MVC + virtual threads
```

!!! success "Verify"
    12 cards. No two services own the same table.

## Day 8 · Sequence diagrams for the key flows

**Features:** platform / enabling work (no catalog feature)

Write each flow as a `sequenceDiagram` in `docs/design/flows/`. Example: OTP login.

```mermaid
sequenceDiagram
  participant App
  participant GW as Gateway
  participant ID as identity
  participant KC as Keycloak
  participant SMS
  App->>GW: POST /auth/otp {phone}
  GW->>ID: (rate limit 3/10min)
  ID->>SMS: send 6-digit code (hash stored, 5 min TTL)
  App->>GW: POST /auth/otp/verify {phone, code}
  ID->>ID: verify hash, attempts < 5
  ID->>KC: token exchange / direct grant for user
  KC-->>ID: access + refresh token
  ID-->>App: tokens (access 15 min, refresh 30 days)
```

!!! success "Verify"
    For every arrow, you can say what happens if it times out.

## Day 9 · Consistency, failures & state machines

**Features:** platform / enabling work (no catalog feature)

**Steps**

1. Write the saga steps and their compensations as a table.
2. Draw the state machines (order, payment, delivery task).
3. Write the failure policy table.

| Saga step | Action | Compensation |
|---|---|---|
| 1 | inventory.reserve | inventory.release |
| 2 | serviceability.reserveSlot | serviceability.releaseSlot |
| 3 | pricing.finalize | — (read-only) |
| 4 | payment.createIntent | payment.cancel / refund |
| 5 | order.create | order.cancel |
| 6 | inventory.confirm | — (final) |

| Failure | Policy |
|---|---|
| HTTP call timeout | 2 s timeout, 3 retries with exponential backoff + jitter, then fail the step |
| Kafka consumer error | 3 retries, then the `<topic>.DLT` dead-letter topic, plus an alert |
| Duplicate request | `Idempotency-Key` → return the stored response |
| Duplicate event | `processed_event(event_id)` table, insert-if-absent |

!!! success "Verify"
    Every failure in the Day 8 flows maps to a row in one of these tables.

## Day 10 · Security, scaling, deployment & ADRs

**Features:** platform / enabling work (no catalog feature)

**Steps**

1. Write the role matrix.
2. Write ADRs 0001–0008 from the [ADR template](../toolkit/adr.md).

| Endpoint group | CUSTOMER | RIDER | OPS | ADMIN | SUPPORT |
|---|---|---|---|---|---|
| Browse, search | ✅ (and anonymous) | | | ✅ | ✅ |
| My cart, my orders | ✅ own only | | | | read |
| Rider tasks | | ✅ own only | read | ✅ | |
| Order queue, stock | | | ✅ own store | ✅ | |
| Catalog, prices, zones | | | | ✅ | |
| Refunds | | | | ✅ | ✅ (≤ ₹1,000) |

!!! success "Verify"
    `docs/adr/0001…0008` are committed and the role matrix is in `docs/design/security.md`.
