# Solution · Phase 7 · Delivery, Notifications & Search (Days 61–70)

<div class="gp-banner" markdown>
delivery-service and notification-service are **WebFlux** (many long-lived connections: live location,
WebSockets/SSE). Search uses **OpenSearch**, fed by events.
</div>

## Day 61 · Delivery schema & riders

**Features:** `RID-002`, `OPS-015`

```sql title="delivery: V1__init.sql"
CREATE TABLE rider (id UUID PRIMARY KEY, user_id UUID UNIQUE NOT NULL, name TEXT NOT NULL, phone TEXT NOT NULL,
  home_store_id UUID NOT NULL, vehicle TEXT NOT NULL, active BOOLEAN NOT NULL DEFAULT true);
CREATE TABLE delivery_task (id UUID PRIMARY KEY, order_id UUID UNIQUE NOT NULL, store_id UUID NOT NULL,
  rider_id UUID REFERENCES rider(id), status TEXT NOT NULL,   -- UNASSIGNED, ASSIGNED, ACCEPTED, PICKED_UP, ARRIVED, DELIVERED, FAILED
  drop_lat DOUBLE PRECISION NOT NULL, drop_lng DOUBLE PRECISION NOT NULL, otp_hash TEXT NOT NULL,
  cod_amount_paise BIGINT NOT NULL DEFAULT 0, cod_collected BOOLEAN NOT NULL DEFAULT false,
  pod_photo_url TEXT, version BIGINT NOT NULL DEFAULT 0, created_at TIMESTAMPTZ NOT NULL DEFAULT now(), updated_at TIMESTAMPTZ NOT NULL DEFAULT now());
```

```java title="online/offline in Redis"
Mono<Void> goOnline(UUID riderId, UUID storeId) {
    return redis.opsForSet().add("riders:online:" + storeId, riderId.toString()).then();
}
```

!!! success "Verify"
    `SMEMBERS riders:online:<store>` lists the rider after `POST /api/v1/rider/me/online`.

## Day 62 · Rider assignment

**Features:** platform / enabling work (no catalog feature)

```java title="nearest free rider with Redis GEO"
Mono<UUID> nearestFree(UUID storeId, Point store) {
    return redis.opsForGeo()
        .radius("riders:geo:" + storeId, new Circle(store, new Distance(3, Metrics.KILOMETERS)),
                GeoRadiusCommandArgs.newGeoRadiusArgs().sortAscending().limit(10))
        .map(r -> UUID.fromString(r.getContent().getName()))
        .filterWhen(this::isFree)                        // not on an active task
        .next();
}
```

```java
@KafkaListener(topics = "grocery.order.order.status-changed.v1", groupId = "delivery")
void onStatus(String v) {                                 // READY_FOR_PICKUP → create a task and assign
    var e = json.readValue(v, StatusChanged.class);
    if (e.to() == READY_FOR_PICKUP) assignment.createAndAssign(e.orderId()).subscribe();
}
```

If no rider is found, retry every 15 s up to 2 min, then publish `delivery.task.unassigned` for an ops alert.

!!! success "Verify"
    With 3 online riders at different distances, the nearest free one gets the task within 30 s.

## Day 63 · Rider task APIs & live location

**Features:** `CUS-112`, `RID-005`, `RID-007`, `RID-008`, `OPS-011`

```java title="location ingest (rider app → every 5 s)"
@PostMapping("/api/v1/rider/me/location")
Mono<Void> location(@AuthenticationPrincipal Jwt jwt, @RequestBody Loc loc) {
    var rider = UUID.fromString(jwt.getClaimAsString("uid"));
    return redis.opsForGeo().add("riders:geo:" + loc.storeId(), new Point(loc.lng(), loc.lat()), rider.toString())
        .then(redis.convertAndSend("track:" + loc.taskId(), json.writeValueAsString(loc)))
        .then();
}
```

```java title="customer tracking stream (SSE)"
@GetMapping(value = "/api/v1/track/{orderId}", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
Flux<ServerSentEvent<String>> track(@PathVariable UUID orderId, @AuthenticationPrincipal Jwt jwt) {
    return ownership.check(orderId, jwt).thenMany(
        redisListener.receive(ChannelTopic.of("track:" + taskIdFor(orderId)))
            .map(m -> ServerSentEvent.builder(m.getMessage()).event("location").build()));
}
```

Pick-up: the rider scans the bag QR (the order number) → `POST /tasks/{id}/picked-up` → order becomes `OUT_FOR_DELIVERY`.

!!! success "Verify"
    `curl -N localhost:8080/api/v1/track/<order>` prints location events while you post locations.

## Day 64 · Proof of delivery & COD

**Features:** `CUS-114`, `RID-009`, `RID-010`, `RID-011`

```java title="domain/DeliveryTask.java"
public DeliveryTask deliver(String otp, PasswordHasher hasher, boolean cashCollected) {
    require(status == ARRIVED || status == PICKED_UP, "not-out-for-delivery");
    if (!hasher.matches(otp, otpHash)) throw new DomainException("wrong-otp", 422, "Wrong OTP");
    if (codAmountPaise > 0 && !cashCollected) throw new DomainException("cod-not-collected", 422, "Collect cash first");
    status = DELIVERED; this.codCollected = codAmountPaise > 0;
    return this;
}
public DeliveryTask customerUnavailable(Instant arrivedAt, Instant now) {   // RID-011
    require(Duration.between(arrivedAt, now).toMinutes() >= 10, "wait-10-min");
    status = FAILED; return this;                                            // → order UNDELIVERED, return to store
}
```

The 4-digit OTP is generated when the task is created. It's sent to the customer by push/SMS and shown on the tracking screen. Store only its hash.

!!! success "Verify"
    A wrong OTP → 422; the right OTP → the order moves to `DELIVERED`, and a COD payment is marked captured.

## Day 65 · Delivery tests & first delivered order

**Features:** platform / enabling work (no catalog feature)

```bash title="scripts/e2e-deliver.sh (after e2e-order.sh)"
./scripts/ops-advance.sh $ORDER PACKING READY_FOR_PICKUP
RT=$(./scripts/login.sh 9000000001 rider)
TASK=$(curl -s -H "Authorization: Bearer $RT" localhost:8080/api/v1/rider/me/tasks | jq -r '.[0].id')
for a in accept picked-up arrived; do curl -s -X POST -H "Authorization: Bearer $RT" localhost:8080/api/v1/rider/tasks/$TASK/$a; done
curl -s -X POST -H "Authorization: Bearer $RT" -H 'content-type: application/json' \
     localhost:8080/api/v1/rider/tasks/$TASK/deliver -d "{\"otp\":\"$(./scripts/dev-otp.sh $ORDER)\",\"cashCollected\":true}"
```

!!! success "Verify"
    🛵 The order shows `DELIVERED`, with the full status history.

## Day 66 · Templates & event consumers

**Features:** `CUS-150`, `ADM-022`

```sql
CREATE TABLE template (code TEXT, channel TEXT, locale TEXT, subject TEXT, body TEXT NOT NULL, PRIMARY KEY (code, channel, locale));
INSERT INTO template VALUES
 ('order.confirmed','PUSH','en',NULL,'Order {{orderNumber}} confirmed. Arriving by {{eta}}.'),
 ('order.confirmed','SMS','en',NULL,'Your order {{orderNumber}} of Rs {{total}} is confirmed. - <AppName>'),
 ('delivery.otp','SMS','en',NULL,'Share OTP {{otp}} with the rider to receive order {{orderNumber}}.'),
 ('order.confirmed','PUSH','hi',NULL,'ऑर्डर {{orderNumber}} कन्फर्म हो गया।');
```

!!! note "India SMS rules (DLT)"
    Commercial SMS in India must use **DLT-registered templates and sender IDs** (TRAI). Register your
    entity and templates with your SMS provider early, because approval takes days.

!!! success "Verify"
    Placing an order creates `notification` rows for PUSH and SMS with rendered text.

## Day 67 · Channels: SMS, push, email

**Features:** `CUS-011`, `CUS-153`

```java title="push via Firebase Admin SDK"
Mono<String> push(String token, String title, String body, Map<String, String> data) {
    var msg = Message.builder().setToken(token)
        .setNotification(Notification.builder().setTitle(title).setBody(body).build())
        .putAllData(data)                                  // e.g. {"deeplink":"grocery://order/123"}
        .build();
    return Mono.fromFuture(toCompletable(FirebaseMessaging.getInstance().sendAsync(msg)));
}
```

Respect `notification_preference` (CUS-011) and quiet hours (10pm–8am) for marketing. Transactional messages always go out.
Failures: 3 retries, then the DLQ.

!!! success "Verify"
    A real Android phone receives the "Order confirmed" push.

## Day 68 · Index products in OpenSearch

**Features:** `CUS-040`

```json title="search/index-products.json"
{
  "settings": {
    "analysis": {
      "filter": {
        "grocery_synonyms": { "type": "synonym_graph", "synonyms": ["atta, aata, wheat flour", "dahi, curd, yogurt", "jeera, cumin", "aloo, potato", "pyaz, onion"] },
        "edge": { "type": "edge_ngram", "min_gram": 2, "max_gram": 15 }
      },
      "analyzer": {
        "name_index":  { "tokenizer": "standard", "filter": ["lowercase", "asciifolding", "edge"] },
        "name_search": { "tokenizer": "standard", "filter": ["lowercase", "asciifolding", "grocery_synonyms"] }
      }
    }
  },
  "mappings": { "properties": {
    "name": { "type": "text", "analyzer": "name_index", "search_analyzer": "name_search" },
    "brand": { "type": "keyword" }, "categoryIds": { "type": "keyword" },
    "inStockStores": { "type": "keyword" }, "pricePaise": { "type": "long" },
    "discountPct": { "type": "integer" }, "foodType": { "type": "keyword" }, "popularity": { "type": "float" }
  } }
}
```

A consumer builds one document per SKU from `catalog.product.*`, `pricing.price.changed`, and `inventory.availability.changed`.

!!! success "Verify"
    Change a price; within 5 s, the search result shows the new price.

## Day 69 · Search API

**Features:** `CUS-041`, `CUS-043`, `CUS-044`, `CUS-048`

```java
var query = Query.of(q -> q.functionScore(fs -> fs
    .query(b -> b.bool(bool -> bool
        .must(m -> m.multiMatch(mm -> mm.query(text).fields("name^3", "brand^2").fuzziness("AUTO")))
        .filter(f -> f.term(t -> t.field("inStockStores").value(storeId.toString())))))
    .functions(fn -> fn.fieldValueFactor(v -> v.field("popularity").modifier(FieldValueFactorModifier.Log1p)))));
```

Facets: terms aggregations on `brand` and `foodType`, plus a range aggregation on `pricePaise`. Suggest: a `match_phrase_prefix` on `name`, limit 8.
No results (CUS-048): retry with `fuzziness: 2`, then fall back to the top products in the matched category.

!!! success "Verify"
    "amul milk" → Amul milk SKUs ranked 1–3; "aata" finds atta.

## Day 70 · Relevance tests & review

**Features:** platform / enabling work (no catalog feature)

```yaml title="search/golden-queries.yml"
- { q: "amul milk", expect_top3_brand: "Amul" }
- { q: "aata",      expect_top3_name_contains: "Atta" }
- { q: "tomatos",   expect_top3_name_contains: "Tomato" }
- { q: "paneer",    expect_top1_category: "dairy" }
```

A JUnit test loads the golden set against a Testcontainers OpenSearch and fails if more than 5% of queries regress.

!!! success "Verify"
    The golden set passes, and you've demoed the backend to someone. Tag `backend-mvp`.
