# Phase 6 · Checkout & Orders (Days 46–60)

<div class="gp-banner" markdown>
**Goal:** the hardest part of the system. A customer pays and an order is created, and **every failure is
handled**: payment fails, stock runs out, the user double-clicks, a webhook arrives twice.
</div>

## payment-service (Days 46–49)

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>46</span>

### Payment schema & gateway choice
- `payment_intent`, `payment_attempt`, `refund`, `webhook_event` (raw payload).
- Create a Razorpay or Cashfree **test account**; write an ADR for the choice.

<div class="gp-done" markdown>**Done when:** the migration runs and the gateway sandbox credentials are stored as secrets, not in Git.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>47</span>

### Create payment intent
- `POST /payments/intents` creates a gateway order and returns the client data the app needs to open the payment sheet.
- Add a `PaymentGateway` port in the domain and a Razorpay adapter in infrastructure.

<div class="gp-done" markdown>**Done when:** a test UPI payment completes in the sandbox.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>48</span>

### Webhooks & idempotency
- `POST /payments/webhooks/razorpay`: verify the signature, store the raw event, dedupe by event id.
- Publish `payment.payment.succeeded` / `failed` via the outbox; a reconciliation job checks gateway status for intents stuck in PENDING.

<div class="gp-done" markdown>**Done when:** sending the same webhook 3 times creates exactly 1 success event.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>49</span>

### Refunds, COD & tests
- Full and partial refunds; consume `order.cancelled` to trigger refunds.
- Cash on delivery as a payment method with no gateway call.

<div class="gp-done" markdown>**Done when:** full and partial refunds work in the sandbox; WireMock tests cover gateway errors.</div>
</div>

## order-service (Days 50–53)

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>50</span>

### Order schema
- `customer_order` (with an address snapshot), `order_line` (with price snapshots), `order_status_history`.
- Generate human-friendly order numbers.

<div class="gp-done" markdown>**Done when:** the migration runs; order numbers look like `GR-2611-000123`.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>51</span>

### Order state machine (pure domain)
- A sealed `OrderStatus` with allowed transitions as in the [state diagram](../blueprint/system-design.md#5-order-state-machine).
- Illegal transitions throw a domain exception, which becomes a 409 ProblemDetail.

<div class="gp-done" markdown>**Done when:** unit tests cover every allowed and forbidden transition.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>52</span>

### Order APIs
- Customer: `GET /orders`, `GET /orders/{id}`, `POST /orders/{id}/cancel` (before PACKING only).
- Ops: an order queue by store and status, plus status updates.
- "Buy again" list, reorder, and GST tax-invoice PDF with per-financial-year invoice numbering.

<div class="gp-done" markdown>**Done when:** a customer sees only their own orders (security test).</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>53</span>

### Order events & tests
- Publish `order.placed`, `order.cancelled`, and `order.status-changed`.
- Consume `delivery.*` events to move the status forward.

<div class="gp-done" markdown>**Done when:** every status change produces exactly one event and one history row.</div>
</div>

## checkout-orchestrator (Days 54–60)

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>54</span>

### Saga design & schema
- `checkout_session` (status, cart snapshot, totals) and `saga_step` (step, status, attempts, error).
- Steps: VALIDATE → RESERVE_STOCK → RESERVE_SLOT → PRICE → CREATE_PAYMENT → AWAIT_PAYMENT → CREATE_ORDER → CONFIRM.

<div class="gp-done" markdown>**Done when:** the saga state machine is drawn and unit-tested with fake ports.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>55</span>

### Steps 1–3: validate, reserve stock & slot
- `POST /checkouts` with an `Idempotency-Key`: the same key returns the same checkout.
- Call inventory and serviceability through HTTP clients with timeouts and retries.

<div class="gp-done" markdown>**Done when:** running out of stock returns a clear 409 listing the affected items.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>56</span>

### Steps 4–5: price & payment intent
- Finalize the price; reject if it differs from what the user saw (stale cart → ask them to confirm again).
- Create the payment intent.

<div class="gp-done" markdown>**Done when:** the checkout returns the payment-sheet data with the exact total.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>57</span>

### Steps 6–7: await payment & create order
- Consume `payment.payment.succeeded`, create the order (PLACED), then confirm the reservation and the order (CONFIRMED).
- COD path: skip the payment step.

<div class="gp-done" markdown>**Done when:** a sandbox payment produces a PLACED order, and the CONFIRM step moves it to CONFIRMED.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>58</span>

### Compensations
- Payment failed or timed out → release stock and slot, mark the checkout FAILED.
- Order creation failed after payment → refund automatically, then release.

<div class="gp-done" markdown>**Done when:** every failure point in the saga is covered by a test and leaves no stock or slot held.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>59</span>

### Timeouts, retries & chaos tests
- A scheduler times out checkouts with no payment after 10 minutes (BR-06). This is shorter than inventory's 15-minute reservation TTL, so checkout always releases stock itself; the TTL only catches holds a crashed checkout left behind.
- Kill a service mid-saga in a test (Testcontainers) and check the saga resumes from `saga_step`.

<div class="gp-done" markdown>**Done when:** the saga resumes correctly after the service is killed mid-checkout.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>60</span>

### End-to-end: first paid order 💳
- A full E2E test through the gateway; check the traces in Tempo.
- **Review:** update the plan and the ADRs.

<div class="gp-done" markdown>**Done when:** 💳 **first paid order:** a script logs in → adds to cart → checks out → pays in the sandbox → sees the order.</div>
</div>

