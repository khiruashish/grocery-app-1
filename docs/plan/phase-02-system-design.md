# Phase 2 · System Design (Days 6–10)

<div class="gp-banner" markdown>
**Goal:** decide the services and how they talk. **Output:** the
[system design](../blueprint/system-design.md) diagrams, the service list, the key sequence diagrams,
and ADRs.
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>6</span>

### Domain model: event storming
- On a whiteboard or Miro, write every **domain event** in past tense in orange: *ProductPublished,
  ItemAddedToCart, StockReserved, PaymentSucceeded, OrderPlaced, RiderAssigned, OrderDelivered…*
- Put them in time order, then add the **commands** (blue) and **actors** (yellow) that cause them.
- Circle groups of events that belong together. These are your **bounded contexts**.

<div class="gp-done" markdown>**Done when:** a photo or export of the board is in `docs/design/` and you
have 10–14 candidate contexts.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>7</span>

### Service boundaries & C4 diagrams
- Turn the contexts into services using the [3-question test](../start/how-many-microservices.md#how-to-find-service-boundaries).
- Confirm the **12 MVP services** and write one paragraph per service: what it owns and what it must never
  do.
- Draw the C4 **context** and **container** diagrams in Mermaid.

<div class="gp-done" markdown>**Done when:** `docs/design/services.md` lists every service with its owner,
data, and responsibilities.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>8</span>

### Sequence diagrams for the key flows
- Draw sequence diagrams for: **OTP login**, **browse with store-specific stock**, **checkout saga**,
  **payment webhook**, **cancel and refund**, **rider assignment and delivery**.
- For each step, mark it **sync** (REST) or **async** (Kafka).

<div class="gp-done" markdown>**Done when:** the six flows are drawn and reviewed. For each one you can
answer "what happens if this step fails?"</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>9</span>

### Consistency, failures & state machines
- Choose a **saga** for checkout (orchestration) and write down each compensation step.
- Draw the **order**, **payment**, and **delivery task** state machines.
- Decide on idempotency (`Idempotency-Key`), the **outbox** for events, retries with backoff, and
  dead-letter topics.

<div class="gp-done" markdown>**Done when:** every state machine is drawn and every failure in the
Day 8 flows has a defined recovery.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>10</span>

### Security, scaling, deployment & ADRs
- **Security:** OAuth2 / OIDC with Keycloak; roles CUSTOMER, RIDER, OPS, ADMIN; the gateway validates
  JWTs and each service checks `@PreAuthorize`.
- **Scaling:** Redis caching for catalog/price, the search index, HPA on Kubernetes, read replicas
  later.
- Draw the **deployment diagram**.
- Write **ADRs** for the big decisions: microservices in a monorepo, PostgreSQL, Kafka, saga, Flutter,
  Angular.

<div class="gp-done" markdown>**Done when:** the review is passed and `docs/adr/0001…0008` are
committed.</div>
</div>
