# Solution · Phase 6 · Checkout & Orders (Days 46–60)

<div class="gp-banner" markdown>
The money phase. Two rules: **never trust the client** (re-price on the server) and **never trust a single
message** (dedupe webhooks and events, reconcile with the gateway).
</div>

## Day 46 · Payment schema & gateway choice

**Features:** platform / enabling work (no catalog feature)

**Steps**

1. Sign up for Razorpay (or Cashfree) and switch to **Test mode**. Copy the key id/secret and the webhook secret.
2. Store them as environment variables or in a secrets manager, never in Git. Add `*.env` to `.gitignore`.
3. Write `docs/adr/0009-payment-gateway.md`.
4. Migrate: `payment_intent`, `payment_attempt`, `refund`, `webhook_event`, `outbox_event` (drafts from Day 13).

```properties
payment.razorpay.key-id=${RAZORPAY_KEY_ID}
payment.razorpay.key-secret=${RAZORPAY_KEY_SECRET}
payment.razorpay.webhook-secret=${RAZORPAY_WEBHOOK_SECRET}
```

!!! success "Verify"
    `git grep -i rzp_` finds nothing.

## Day 47 · Create payment intent

**Features:** `CUS-090`, `CUS-091`, `CUS-092`, `CUS-094`

```java title="domain/PaymentGateway.java (port)"
public interface PaymentGateway {
    GatewayOrder createOrder(UUID intentId, Money amount);            // receipt = intentId
    GatewayStatus fetchStatus(String gatewayOrderId);
    GatewayRefund refund(String gatewayPaymentId, Money amount, UUID refundId);
}
```

```java title="infrastructure/RazorpayGateway.java (REST, no SDK needed)"
@Component
class RazorpayGateway implements PaymentGateway {
    private final RestClient http;
    RazorpayGateway(RestClient.Builder b, RazorpayProps p) {
        this.http = b.baseUrl("https://api.razorpay.com/v1")
                     .defaultHeaders(h -> h.setBasicAuth(p.keyId(), p.keySecret())).build();
    }
    public GatewayOrder createOrder(UUID intentId, Money amount) {
        var body = Map.of("amount", amount.paise(), "currency", "INR", "receipt", intentId.toString());
        var res = http.post().uri("/orders").body(body).retrieve().body(RazorpayOrder.class);
        return new GatewayOrder(res.id(), res.amount());
    }
    // fetchStatus → GET /orders/{id}/payments ; refund → POST /payments/{id}/refund
}
```

The app opens the Razorpay checkout with `order_id`. Web uses `checkout.js`; Flutter uses the `razorpay_flutter` plugin.

!!! success "Verify"
    A test payment with UPI id `success@razorpay` succeeds in the dashboard.

## Day 48 · Webhooks & idempotency

**Features:** `CUS-102`

```java title="api/WebhookController.java"
@PostMapping("/api/v1/payments/webhooks/razorpay")
ResponseEntity<Void> webhook(@RequestHeader("X-Razorpay-Signature") String sig,
                             @RequestHeader("X-Razorpay-Event-Id") String eventId,
                             @RequestBody String rawBody) {             // raw body: the signature is over exact bytes
    if (!signatures.valid(rawBody, sig)) return ResponseEntity.status(401).build();
    webhooks.handle(eventId, rawBody);                                  // dedupe on webhook_event.id
    return ResponseEntity.ok().build();                                 // reply fast; work is transactional + outbox
}
```

```java title="HMAC check"
boolean valid(String body, String sig) {
    var mac = Mac.getInstance("HmacSHA256");
    mac.init(new SecretKeySpec(secret.getBytes(UTF_8), "HmacSHA256"));
    byte[] expected = HexFormat.of().formatHex(mac.doFinal(body.getBytes(UTF_8))).getBytes(UTF_8);
    return MessageDigest.isEqual(expected, sig.getBytes(UTF_8));        // constant-time compare
}
```

Allow the webhook path without a JWT in `SecurityConfig` (`permitAll`); the signature is its authentication.
Add a reconciliation job: every 2 min, `fetchStatus` for intents in PENDING for more than 5 min.

!!! success "Verify"
    Replay the same webhook 3× (with `ngrok` or the dashboard's "resend"): one `payment.succeeded` event.

## Day 49 · Refunds, COD & tests

**Features:** `CUS-093`, `CUS-101`, `FIN-003`

```java
@KafkaListener(topics = "grocery.order.order.cancelled.v1", groupId = "payment")
@Transactional
void onOrderCancelled(String value) {
    var e = json.readValue(value, OrderCancelled.class);
    if (!processed.markIfNew(e.eventId())) return;
    intents.findByCheckout(e.checkoutId()).filter(PaymentIntent::isCaptured)
           .ifPresent(i -> refunds.start(i, e.refundAmount(), "ORDER_CANCELLED"));   // partial or full
}
```

COD: `PaymentIntent.cod(amount)` goes straight to `AUTHORIZED_COD` with no gateway call. The rider marks it `CAPTURED` on cash collection (Day 64).
Enforce BR-04 (the COD limit) in the domain.

```java title="WireMock test for gateway errors"
stubFor(post("/v1/orders").willReturn(serverError()));
assertThatThrownBy(() -> service.createIntent(cmd)).isInstanceOf(DependencyException.class);
```

!!! success "Verify"
    Full and partial refunds appear in the Razorpay test dashboard.

## Day 50 · Order schema

**Features:** platform / enabling work (no catalog feature)

```sql title="order: V1__init.sql"
CREATE SEQUENCE order_seq;
CREATE TABLE customer_order (
  id UUID PRIMARY KEY, order_number TEXT UNIQUE NOT NULL, checkout_id UUID UNIQUE NOT NULL,
  user_id UUID NOT NULL, store_id UUID NOT NULL, status TEXT NOT NULL,
  items_paise BIGINT NOT NULL, fees_paise BIGINT NOT NULL, tax_paise BIGINT NOT NULL, total_paise BIGINT NOT NULL,
  payment_method TEXT NOT NULL, delivery_address JSONB NOT NULL, slot_id UUID,
  invoice_number TEXT UNIQUE, version BIGINT NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(), updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE order_line (id UUID PRIMARY KEY, order_id UUID NOT NULL REFERENCES customer_order(id),
  sku_id UUID NOT NULL, name_snapshot TEXT NOT NULL, pack_size TEXT NOT NULL, qty INT NOT NULL,
  unit_price_paise BIGINT NOT NULL, mrp_paise BIGINT NOT NULL, taxable_paise BIGINT NOT NULL,
  cgst_paise BIGINT NOT NULL, sgst_paise BIGINT NOT NULL, igst_paise BIGINT NOT NULL, hsn TEXT NOT NULL,
  fulfilled_qty INT);
CREATE TABLE order_status_history (id UUID PRIMARY KEY, order_id UUID NOT NULL REFERENCES customer_order(id),
  from_status TEXT, to_status TEXT NOT NULL, actor TEXT NOT NULL, at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE INDEX ix_order_user ON customer_order(user_id, created_at DESC);
CREATE INDEX ix_order_store_status ON customer_order(store_id, status) WHERE status IN ('CONFIRMED','PACKING','READY_FOR_PICKUP');
```

```java
String orderNumber(Instant now, long seq) {       // GR-2611-000123 (yyMM + sequence)
    return "GR-%s-%06d".formatted(DateTimeFormatter.ofPattern("yyMM").withZone(IST).format(now), seq);
}
```

!!! success "Verify"
    The migration runs, and two inserts get consecutive numbers.

## Day 51 · Order state machine (pure domain)

**Features:** platform / enabling work (no catalog feature)

```java title="domain/OrderStatus.java"
public enum OrderStatus {
    PLACED, CONFIRMED, PACKING, READY_FOR_PICKUP, OUT_FOR_DELIVERY, DELIVERED, UNDELIVERED, CANCELLED;

    private static final Map<OrderStatus, Set<OrderStatus>> NEXT = Map.of(
        PLACED, EnumSet.of(CONFIRMED, CANCELLED),
        CONFIRMED, EnumSet.of(PACKING, CANCELLED),
        PACKING, EnumSet.of(READY_FOR_PICKUP, CANCELLED),
        READY_FOR_PICKUP, EnumSet.of(OUT_FOR_DELIVERY),
        OUT_FOR_DELIVERY, EnumSet.of(DELIVERED, UNDELIVERED),
        UNDELIVERED, EnumSet.of(OUT_FOR_DELIVERY, CANCELLED),
        DELIVERED, EnumSet.noneOf(OrderStatus.class),
        CANCELLED, EnumSet.noneOf(OrderStatus.class));

    public OrderStatus to(OrderStatus next) {
        if (!NEXT.get(this).contains(next)) throw new IllegalTransitionException(this, next);   // → 409
        return next;
    }
    public boolean customerCancellable() { return this == PLACED || this == CONFIRMED; }      // BR-05
}
```

```java title="test: every pair"
@ParameterizedTest @MethodSource("allPairs")
void transitions(OrderStatus from, OrderStatus to, boolean allowed) {
    if (allowed) assertThat(from.to(to)).isEqualTo(to);
    else assertThatThrownBy(() -> from.to(to)).isInstanceOf(IllegalTransitionException.class);
}
```

!!! success "Verify"
    64 parameterised cases (8 × 8) are green.

## Day 52 · Order APIs

**Features:** `CUS-033`, `CUS-115`, `CUS-116`, `CUS-117`, `CUS-118`, `FIN-002`

```java
@GetMapping("/api/v1/orders/{id}") @PreAuthorize("hasRole('CUSTOMER')")
OrderDto get(@AuthenticationPrincipal Jwt jwt, @PathVariable UUID id) {
    return orders.findForUser(id, uid(jwt)).map(OrderDto::from)
                 .orElseThrow(() -> new NotFoundException("order"));   // 404, not 403: don't reveal it exists
}
@PostMapping("/api/v1/orders/{id}/cancel") @PreAuthorize("hasRole('CUSTOMER')")
OrderDto cancel(@AuthenticationPrincipal Jwt jwt, @PathVariable UUID id, @RequestHeader("Idempotency-Key") String key) { ... }
@GetMapping("/api/v1/orders/buy-again") List<SkuRef> buyAgain(@AuthenticationPrincipal Jwt jwt) { ... }   // CUS-033
@GetMapping(value = "/api/v1/orders/{id}/invoice", produces = "application/pdf") byte[] invoice(...) { ... }  // CUS-116
```

**Invoice:** generate the PDF with OpenPDF or Flying Saucer from a Thymeleaf HTML template. It needs GSTIN,
invoice number per financial year (`INV/2026-27/000123`), HSN, taxable value, and CGST/SGST per line.

!!! success "Verify"
    A security test shows user B gets 404 for user A's order. The invoice PDF opens and its totals match the order.

## Day 53 · Order events & tests

**Features:** `CUS-111`

```java title="domain → application: one method changes status, writes history, emits the event"
@Transactional
public Order transition(UUID id, OrderStatus next, String actor) {
    var o = repo.get(id);
    var from = o.status();
    o.moveTo(next);
    repo.save(o);
    history.record(o.id(), from, next, actor);
    outbox.publish("order.order", o.id(), "order.order.status-changed", new StatusChanged(o.id(), from, next));
    if (next == OrderStatus.CANCELLED) outbox.publish("order.order", o.id(), "order.order.cancelled", OrderCancelled.from(o));
    return o;
}
```

!!! success "Verify"
    An IT drives an order through every state: N transitions → N history rows → N events.

## Day 54 · Saga design & schema

**Features:** platform / enabling work (no catalog feature)

```sql title="checkout: V1__init.sql"
CREATE TABLE checkout_session (id UUID PRIMARY KEY, idempotency_key TEXT UNIQUE NOT NULL, user_id UUID NOT NULL,
  store_id UUID NOT NULL, status TEXT NOT NULL, step TEXT NOT NULL, cart_snapshot JSONB NOT NULL,
  quoted_total_paise BIGINT, payment_intent_id UUID, order_id UUID, failure_reason TEXT,
  expires_at TIMESTAMPTZ NOT NULL, version BIGINT NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(), updated_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE saga_step (checkout_id UUID REFERENCES checkout_session(id), step TEXT NOT NULL, status TEXT NOT NULL,
  attempts INT NOT NULL DEFAULT 0, error TEXT, at TIMESTAMPTZ NOT NULL DEFAULT now(), PRIMARY KEY (checkout_id, step));
```

```java title="domain/CheckoutSaga.java"
public sealed interface Step permits Validate, ReserveStock, ReserveSlot, Price, CreatePayment, AwaitPayment, CreateOrder, Confirm {}
// Each step: execute(ctx) → StepResult.Next | StepResult.Wait | StepResult.Fail(reason)
//            compensate(ctx) for ReserveStock, ReserveSlot, CreatePayment, CreateOrder
```

!!! success "Verify"
    A unit test with in-memory fake ports runs the whole saga, and a failure at each step compensates the earlier steps.

## Day 55 · Steps 1–3: validate, reserve stock & slot

**Features:** `CUS-086`, `CUS-087`

```java
@PostMapping("/api/v1/checkouts") @ResponseStatus(HttpStatus.ACCEPTED)
CheckoutDto start(@AuthenticationPrincipal Jwt jwt, @RequestHeader("Idempotency-Key") String key, @Valid @RequestBody StartCheckout body) {
    return CheckoutDto.from(checkout.startOrGet(key, uid(jwt), body));     // same key → same session
}
```

```properties title="HTTP client resilience"
spring.http.client.connect-timeout=1s
spring.http.client.read-timeout=2s
```

Wrap the calls with Spring Retry (`@Retryable(maxAttempts = 3, backoff = @Backoff(delay = 200, multiplier = 2))`)
or Resilience4j. **Only retry idempotent calls.** Every call here passes the checkoutId, so they all are.

!!! success "Verify"
    Out of stock → **409** with `{"shortages":[{"skuId":"…","available":2}]}`.

## Day 56 · Steps 4–5: price & payment intent

**Features:** `CUS-085`

```java
var quote = pricing.quote(session.storeId(), session.lines(), session.deliveryState());
if (quote.total().paise() != body.expectedTotalPaise())
    throw new DomainException("price-changed", 409, "Prices changed. Please review your cart.", Map.of("newTotal", quote.total().paise()));
var intent = payment.createIntent(session.id(), quote.total(), body.method());
```

!!! success "Verify"
    The response contains `razorpayOrderId` and an amount equal to the quote.

## Day 57 · Steps 6–7: await payment & create order

**Features:** `CUS-110`

```java
@KafkaListener(topics = "grocery.payment.payment.succeeded.v1", groupId = "checkout")
@Transactional
void onPaid(String v) {
    var e = json.readValue(v, PaymentSucceeded.class);
    if (!processed.markIfNew(e.eventId())) return;
    saga.resume(e.checkoutId(), new PaymentConfirmed(e.intentId()));     // → CreateOrder → Confirm
}
```

COD skips `AwaitPayment`: the `CreatePayment` step returns `Next` immediately.

!!! success "Verify"
    Pay in the sandbox → the order is created as `PLACED`; once the `Confirm` step runs, `GET /checkouts/{id}` shows `COMPLETED` with an `orderId`, and the order is `CONFIRMED`.

## Day 58 · Compensations

**Features:** `CUS-100`

```java
void compensate(CheckoutSession s, String reason) {
    if (s.reached(CREATE_ORDER) && s.orderId() != null) order.cancel(s.orderId(), "SAGA_COMPENSATION");
    if (s.reached(CREATE_PAYMENT) && s.paymentCaptured()) payment.refund(s.paymentIntentId(), "SAGA_COMPENSATION");
    if (s.reached(RESERVE_SLOT)) serviceability.releaseSlot(s.slotId(), s.id());
    if (s.reached(RESERVE_STOCK)) inventory.release(s.id());
    s.fail(reason);                                                       // FAILED, keep the failure reason
}
```

Payment retry (CUS-100): if the payment fails, keep the session `AWAITING_PAYMENT` with its reservations until it expires,
and let the app create a new attempt on the same intent.

!!! success "Verify"
    Tests: a failure injected at each step leaves `reserved = 0`, `booked = 0`, and no captured payment.

## Day 59 · Timeouts, retries & chaos tests

**Features:** platform / enabling work (no catalog feature)

```java
@Scheduled(fixedDelay = 30_000)
void expire() { sessions.findAwaitingPaymentBefore(clock.instant(), 100).forEach(s -> saga.timeout(s.id())); }

@EventListener(ApplicationReadyEvent.class)
void resumeInFlight() { sessions.findInProgress().forEach(s -> saga.resume(s.id(), Resume.INSTANCE)); }  // after a crash
```

```java title="chaos IT (Testcontainers + Toxiproxy)"
@Container static ToxiproxyContainer toxi = new ToxiproxyContainer("ghcr.io/shopify/toxiproxy:2.12.0");
// add 3 s latency to inventory → saga retries, then fails cleanly with compensation
```

!!! success "Verify"
    Kill `checkout-orchestrator` mid-saga and restart it: the checkout finishes (or compensates). Nothing is stuck.

## Day 60 · End-to-end: first paid order

**Features:** platform / enabling work (no catalog feature)

```bash title="scripts/e2e-order.sh"
TOKEN=$(./scripts/login.sh 9876543210)
KEY=$(uuidgen)
CO=$(curl -s -X POST localhost:8080/api/v1/checkouts -H "Authorization: Bearer $TOKEN" -H "Idempotency-Key: $KEY" \
      -H 'content-type: application/json' -d '{"addressId":"…","slotId":null,"method":"COD","expectedTotalPaise":12900}' | jq -r .id)
sleep 2
curl -s localhost:8080/api/v1/checkouts/$CO -H "Authorization: Bearer $TOKEN" | jq '{status, orderId}'
```

!!! success "Verify"
    💳 The script prints `COMPLETED` and an order id. In Tempo, one trace spans gateway → checkout → inventory → pricing → payment → order.
