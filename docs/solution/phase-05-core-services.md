# Solution · Phase 5 · Core Services (Days 26–45)

<div class="gp-banner" markdown>
Every service starts with the same 3 commands ([Day 21](phase-04-foundations.md#day-21-the-service-template)),
then **migration → domain → application → infrastructure → api → events → tests**, in that order.
</div>

## Day 26 · Identity schema & user registration

**Features:** platform / enabling work (no catalog feature)

```sql title="identity: V1__init.sql"
CREATE TABLE app_user (
  id UUID PRIMARY KEY, phone TEXT UNIQUE NOT NULL, email TEXT UNIQUE, name TEXT,
  keycloak_id TEXT UNIQUE, status TEXT NOT NULL DEFAULT 'ACTIVE',
  version BIGINT NOT NULL DEFAULT 0, created_at TIMESTAMPTZ NOT NULL DEFAULT now(), updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE user_role (user_id UUID REFERENCES app_user(id), role TEXT NOT NULL, PRIMARY KEY (user_id, role));
CREATE TABLE address (
  id UUID PRIMARY KEY, user_id UUID NOT NULL REFERENCES app_user(id), label TEXT NOT NULL,
  line1 TEXT NOT NULL, line2 TEXT, landmark TEXT, city TEXT NOT NULL, pincode CHAR(6) NOT NULL,
  lat DOUBLE PRECISION NOT NULL, lng DOUBLE PRECISION NOT NULL,   -- coordinates, not money: double is fine
  instructions TEXT, contactless BOOLEAN NOT NULL DEFAULT false, is_default BOOLEAN NOT NULL DEFAULT false,
  deleted_at TIMESTAMPTZ, created_at TIMESTAMPTZ NOT NULL DEFAULT now(), updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE otp_challenge (
  phone TEXT PRIMARY KEY, code_hash TEXT NOT NULL, attempts INT NOT NULL DEFAULT 0, expires_at TIMESTAMPTZ NOT NULL
);
```

```java title="application/RegisterUser.java"
@Service
public class RegisterUser {
    private final UserRepository users; private final IdentityProvider idp; private final OutboxPublisher outbox;
    public RegisterUser(UserRepository users, IdentityProvider idp, OutboxPublisher outbox) { this.users = users; this.idp = idp; this.outbox = outbox; }

    @Transactional
    public User registerOrGet(PhoneNumber phone) {
        return users.findByPhone(phone).orElseGet(() -> {
            String kcId = idp.createUser(phone);                 // port → Keycloak Admin API adapter
            try {
                var user = users.save(User.newCustomer(phone, kcId));
                outbox.publish("identity.user", user.id(), "identity.user.registered", Map.of("userId", user.id()));
                return user;
            } catch (RuntimeException e) { idp.deleteUser(kcId); throw e; }   // compensate
        });
    }
}
```

!!! success "Verify"
    A Testcontainers IT: calling `registerOrGet` twice with the same phone gives one row and one event.

## Day 27 · Mobile OTP login

**Features:** `CUS-002`

```java title="domain/OtpPolicy.java (pure, unit-tested)"
public record OtpPolicy(int maxAttempts, Duration ttl) {
    public static final OtpPolicy DEFAULT = new OtpPolicy(5, Duration.ofMinutes(5));
    public VerifyResult verify(OtpChallenge c, String code, Instant now, PasswordHasher hasher) {
        if (now.isAfter(c.expiresAt())) return VerifyResult.EXPIRED;
        if (c.attempts() >= maxAttempts) return VerifyResult.LOCKED;
        return hasher.matches(code, c.codeHash()) ? VerifyResult.OK : VerifyResult.WRONG;
    }
}
```

```java title="api/AuthController.java"
@RestController @RequestMapping("/api/v1/auth/otp")
class AuthController {
    private final OtpLogin otp;
    AuthController(OtpLogin otp) { this.otp = otp; }
    @PostMapping ResponseEntity<Void> send(@Valid @RequestBody SendOtp req) { otp.send(req.phone()); return ResponseEntity.accepted().build(); }
    @PostMapping("/verify") TokenResponse verify(@Valid @RequestBody VerifyOtp req) { return otp.verify(req.phone(), req.code()); }
}
record SendOtp(@Pattern(regexp = "^[6-9]\\d{9}$") String phone) {}
record VerifyOtp(@Pattern(regexp = "^[6-9]\\d{9}$") String phone, @Pattern(regexp = "^\\d{6}$") String code) {}
```

Token issuing: the simplest robust approach is a **Keycloak custom authenticator** (an SMS OTP flow). The
alternative is token exchange: identity-service verifies the OTP, then asks Keycloak for tokens for that user.
Write an ADR for your choice. Locally, log the OTP instead of sending an SMS.

```bash
curl -X POST localhost:8080/api/v1/auth/otp -H 'content-type: application/json' -d '{"phone":"9876543210"}'
```

!!! success "Verify"
    The right code returns tokens; the 6th wrong code returns **423 Locked** (ProblemDetail).

## Day 28 · Profile, addresses & tests

**Features:** `CUS-007`, `CUS-008`, `CUS-010`, `CUS-015`, `CUS-017`, `CUS-083`

```java title="api/AddressController.java"
@RestController @RequestMapping("/api/v1/users/me/addresses")
@PreAuthorize("hasRole('CUSTOMER')")
class AddressController {
    private final ManageAddresses addresses;
    AddressController(ManageAddresses addresses) { this.addresses = addresses; }
    @GetMapping List<AddressDto> list(@AuthenticationPrincipal Jwt jwt) { return addresses.list(userId(jwt)).stream().map(AddressDto::from).toList(); }
    @PostMapping @ResponseStatus(HttpStatus.CREATED)
    AddressDto add(@AuthenticationPrincipal Jwt jwt, @Valid @RequestBody NewAddress body) { return AddressDto.from(addresses.add(userId(jwt), body.toCommand())); }
    @DeleteMapping("/{id}") @ResponseStatus(HttpStatus.NO_CONTENT)
    void delete(@AuthenticationPrincipal Jwt jwt, @PathVariable UUID id) { addresses.softDelete(userId(jwt), id); }  // checks ownership
    private static UUID userId(Jwt jwt) { return UUID.fromString(jwt.getClaimAsString("uid")); }
}
```

Also add: `consent(user_id, kind, version, accepted_at)` for terms, privacy, and marketing opt-in, and `GET/DELETE /users/me/sessions`
(this calls Keycloak's session API).

!!! success "Verify"
    User A gets **404** for User B's address id (no data leak). `./gradlew :services:identity-service:build` is green.

## Day 29 · Catalog schema

**Features:** `CUS-053`, `CUS-054`

```sql title="catalog: V1__init.sql"
CREATE TABLE category (id UUID PRIMARY KEY, parent_id UUID REFERENCES category(id), name TEXT NOT NULL,
  slug TEXT UNIQUE NOT NULL, image_url TEXT, sort_order INT NOT NULL DEFAULT 0, active BOOLEAN NOT NULL DEFAULT true);
CREATE TABLE brand (id UUID PRIMARY KEY, name TEXT UNIQUE NOT NULL);
CREATE TABLE product (
  id UUID PRIMARY KEY, category_id UUID NOT NULL REFERENCES category(id), brand_id UUID REFERENCES brand(id),
  name TEXT NOT NULL, slug TEXT UNIQUE NOT NULL, description TEXT,
  food_type TEXT CHECK (food_type IN ('VEG','NON_VEG','EGG','NA')),
  attributes JSONB NOT NULL DEFAULT '{}',   -- ingredients, nutrition, allergens, shelf life, origin, manufacturer, fssai
  status TEXT NOT NULL DEFAULT 'DRAFT', version BIGINT NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(), updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE sku (id UUID PRIMARY KEY, product_id UUID NOT NULL REFERENCES product(id), sku_code TEXT UNIQUE NOT NULL,
  pack_size TEXT NOT NULL, net_qty NUMERIC(10,3) NOT NULL, unit TEXT NOT NULL,   -- 1.000 kg → unit price ₹/kg
  barcode TEXT, max_per_order INT NOT NULL DEFAULT 5, active BOOLEAN NOT NULL DEFAULT true);
CREATE TABLE product_image (id UUID PRIMARY KEY, product_id UUID NOT NULL REFERENCES product(id), url TEXT NOT NULL, sort_order INT NOT NULL);
CREATE INDEX ix_product_category ON product(category_id) WHERE status = 'PUBLISHED';
```

!!! success "Verify"
    `R__seed_dev.sql` (repeatable migration, dev profile only) loads 100 products, and `SELECT count(*) FROM sku` is at least 150.

## Day 30 · Admin catalog APIs

**Features:** `CUS-051`, `ADM-002`, `ADM-003`

```java title="domain/Product.java (rules live here)"
public final class Product {
    private ProductStatus status; private final List<Sku> skus; private final List<Image> images;
    // ...
    public void publish() {
        if (skus.stream().noneMatch(Sku::active)) throw new DomainException("product-no-sku", 422, "Add at least one active SKU");
        if (images.isEmpty()) throw new DomainException("product-no-image", 422, "Add at least one image");
        this.status = ProductStatus.PUBLISHED;
    }
}
```

```java
@PostMapping("/api/v1/admin/products/{id}/publish") @PreAuthorize("hasRole('ADMIN')")
ProductDto publish(@PathVariable UUID id) { return ProductDto.from(products.publish(id)); }
```

!!! success "Verify"
    Publishing without an image returns **422** ProblemDetail; with one, **200**.

## Day 31 · Images & customer browse APIs

**Features:** `CUS-030`, `CUS-031`, `CUS-050`

```java title="infrastructure/S3ImageStorage.java (presigned upload)"
public PresignedUpload presign(UUID productId, String contentType) {
    String key = "products/%s/%s".formatted(productId, Ids.newId());
    var req = PutObjectPresignRequest.builder().signatureDuration(Duration.ofMinutes(10))
        .putObjectRequest(b -> b.bucket(bucket).key(key).contentType(contentType)).build();
    return new PresignedUpload(presigner.presignPutObject(req).url().toString(), cdnBase + "/" + key);
}
```

```java title="cached browse"
@Cacheable(cacheNames = "category-products", key = "#categoryId + ':' + #page")
public Page<ProductCard> byCategory(UUID categoryId, int page) { ... }
```

```properties
spring.cache.type=redis
spring.cache.redis.time-to-live=5m
```

!!! success "Verify"
    `hey -n 2000 -c 50 http://localhost:8082/api/v1/products?categoryId=...` gives p95 < 100 ms.

## Day 32 · Catalog events & tests

**Features:** platform / enabling work (no catalog feature)

```java
@Transactional
public Product publish(UUID id) {
    var p = repo.get(id); p.publish(); repo.save(p);
    outbox.publish("catalog.product", p.id(), "catalog.product.published", ProductPublished.from(p));
    return p;
}
```

!!! success "Verify"
    `kafka-console-consumer --topic grocery.catalog.product.published.v1 --from-beginning` shows the event.

## Day 33 · Dark stores & zones with PostGIS

**Features:** `ADM-008`

```java title="Hibernate Spatial / JTS entity"
@Entity @Table(name = "service_zone")
class ServiceZoneEntity {
    @Id UUID id; UUID storeId; @Enumerated(EnumType.STRING) Mode mode; int etaMinutes;
    @Column(columnDefinition = "geometry(Polygon,4326)") org.locationtech.jts.geom.Polygon area;
}
```

```kotlin
implementation("org.hibernate.orm:hibernate-spatial")   // version managed by the Boot BOM
```

Admin upload: accept GeoJSON and convert it with `org.locationtech.jts.io.geojson.GeoJsonReader`.

!!! success "Verify"
    `SELECT ST_IsValid(area) FROM service_zone` returns true for all rows.

## Day 34 · Location → store resolution

**Features:** `CUS-020`, `CUS-021`

```java title="infrastructure/ZoneQueries.java"
public Optional<Resolution> resolve(double lat, double lng) {
    return jdbc.sql("""
        SELECT z.store_id, z.mode, z.eta_minutes FROM service_zone z JOIN dark_store s ON s.id = z.store_id
        WHERE s.active AND ST_Covers(z.area, ST_SetSRID(ST_MakePoint(:lng, :lat), 4326))
        ORDER BY z.eta_minutes LIMIT 1""")
        .param("lat", lat).param("lng", lng)
        .query((rs, i) -> new Resolution(rs.getObject(1, UUID.class), Mode.valueOf(rs.getString(2)), rs.getInt(3)))
        .optional();
}
```

Cache the result in Redis by **geohash precision 7** (~150 m): `serviceability:{geohash}`, TTL 10 min.
Note that `ST_MakePoint` takes **(lng, lat)**, a common bug.

!!! success "Verify"
    A parameterised test with points inside A, inside B, on the border, and outside → A, B, A or B (either), not serviceable.

## Day 35 · Delivery slots & capacity

**Features:** `CUS-024`, `CUS-081`, `CUS-082`, `OPS-012`, `OPS-013`, `ADM-009`

```sql
CREATE TABLE delivery_slot (id UUID PRIMARY KEY, store_id UUID NOT NULL, starts_at TIMESTAMPTZ NOT NULL,
  ends_at TIMESTAMPTZ NOT NULL, capacity INT NOT NULL, booked INT NOT NULL DEFAULT 0,
  CONSTRAINT chk_capacity CHECK (booked <= capacity), UNIQUE (store_id, starts_at));
```

```java title="atomic booking: no race condition"
int updated = jdbc.sql("UPDATE delivery_slot SET booked = booked + 1 WHERE id = ? AND booked < capacity")
                  .param(slotId).update();
if (updated == 0) throw new DomainException("slot-full", 409, "This slot is full");
```

Also add store hours and holidays (`store_hours`, `store_holiday`) and return `nextAvailableSlot` when the store is closed.

!!! success "Verify"
    50 parallel bookings on a slot with capacity 10 → exactly 10 succeed.

## Day 36 · Pricing schema

**Features:** `ADM-006`, `ADM-007`

```sql title="pricing: V1__init.sql"
CREATE TABLE tax_category (code TEXT PRIMARY KEY, hsn TEXT NOT NULL, gst_rate_bp INT NOT NULL CHECK (gst_rate_bp IN (0,500,1200,1800,2800)));
CREATE TABLE sku_tax (sku_id UUID PRIMARY KEY, tax_code TEXT NOT NULL REFERENCES tax_category(code));
CREATE TABLE price (id UUID PRIMARY KEY, sku_id UUID NOT NULL, store_id UUID NOT NULL,
  mrp_paise BIGINT NOT NULL, selling_paise BIGINT NOT NULL CHECK (selling_paise <= mrp_paise),
  valid_from TIMESTAMPTZ NOT NULL, valid_to TIMESTAMPTZ);
CREATE TABLE fee_rule (code TEXT PRIMARY KEY, kind TEXT NOT NULL, amount_paise BIGINT NOT NULL,
  applies_below_paise BIGINT, active BOOLEAN NOT NULL DEFAULT true);   -- DELIVERY, HANDLING, SMALL_CART
```

!!! success "Verify"
    Every seeded SKU has a current price: `SELECT count(*) FROM sku_tax LEFT JOIN price USING (sku_id) WHERE price.id IS NULL` = 0.

## Day 37 · Price & GST engine (pure domain)

**Features:** `CUS-052`, `CUS-074`

```java title="domain/PriceCalculator.java"
public final class PriceCalculator {
    /** Indian retail prices are GST-inclusive: taxable = price × 10000 / (10000 + rate). */
    public Quote quote(List<QuoteLine> lines, FeeRules fees, boolean intraState) {
        var out = new ArrayList<PricedLine>(); Money items = Money.inr(0), mrpTotal = Money.inr(0);
        for (var l : lines) {
            Money gross = l.sellingPrice().times(l.qty());
            long taxable = BigDecimal.valueOf(gross.paise()).multiply(BigDecimal.valueOf(10_000))
                .divide(BigDecimal.valueOf(10_000 + l.gstRateBp()), 0, RoundingMode.HALF_UP).longValueExact();
            long gst = gross.paise() - taxable;
            long cgst = gst / 2, sgst = gst - cgst;                       // the odd paisa goes to SGST
            out.add(new PricedLine(l.skuId(), l.qty(), gross, Money.inr(taxable),
                    intraState ? new Tax(cgst, sgst, 0) : new Tax(0, 0, gst)));
            items = items.plus(gross); mrpTotal = mrpTotal.plus(l.mrp().times(l.qty()));
        }
        Money delivery = items.paise() >= fees.freeDeliveryAbovePaise() ? Money.inr(0) : fees.deliveryFee();
        Money smallCart = items.paise() < fees.smallCartBelowPaise() ? fees.smallCartFee() : Money.inr(0);
        Money total = items.plus(delivery).plus(smallCart).plus(fees.handlingFee());
        return new Quote(out, items, mrpTotal.minus(items) /*savings*/, delivery, smallCart, fees.handlingFee(), total);
    }
}
```

```java title="test"
@Test void gst5PercentInclusive() {   // ₹105 incl. 5% GST → taxable ₹100, CGST ₹2.50, SGST ₹2.50
    var q = calc.quote(List.of(line("105.00", 1, 500)), FEES, true);
    assertThat(q.lines().getFirst().taxable()).isEqualTo(Money.rupees("100.00"));
    assertThat(q.lines().getFirst().tax()).isEqualTo(new Tax(250, 250, 0));
}
```

!!! success "Verify"
    50+ unit tests, run in < 1 s, cover every GST slab, rounding, and both fee thresholds.

## Day 38 · Quote API & tests

**Features:** `CUS-075`, `ADM-005`

```java
@PostMapping("/api/v1/prices/quote")
QuoteDto quote(@Valid @RequestBody QuoteRequest req) { return QuoteDto.from(quotes.quote(req.storeId(), req.lines(), req.deliveryState())); }
```

Scheduled price changes: insert a `price` row with a future `valid_from`. Reads use
`WHERE valid_from <= now() AND (valid_to IS NULL OR valid_to > now())`.

!!! success "Verify"
    A property-based test (jqwik): for random carts, `quote(x)` equals `quote(x)`, and `total = items + fees`.

## Day 39 · Inventory schema

**Features:** `OPS-001`, `OPS-003`

```sql title="inventory: V1__init.sql"
CREATE TABLE stock_item (id UUID PRIMARY KEY, store_id UUID NOT NULL, sku_id UUID NOT NULL,
  on_hand INT NOT NULL CHECK (on_hand >= 0), reserved INT NOT NULL DEFAULT 0 CHECK (reserved >= 0),
  version BIGINT NOT NULL DEFAULT 0, updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (store_id, sku_id), CONSTRAINT chk_not_oversold CHECK (reserved <= on_hand));
CREATE TABLE stock_movement (id UUID PRIMARY KEY, stock_item_id UUID NOT NULL REFERENCES stock_item(id),
  kind TEXT NOT NULL,   -- GRN, ADJUST_DAMAGED, ADJUST_EXPIRED, ADJUST_LOST, SALE, RETURN
  qty INT NOT NULL, reason TEXT, ref_id UUID, created_by UUID, created_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE reservation (id UUID PRIMARY KEY, checkout_id UUID UNIQUE NOT NULL, store_id UUID NOT NULL,
  status TEXT NOT NULL, expires_at TIMESTAMPTZ NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE reservation_line (reservation_id UUID REFERENCES reservation(id), sku_id UUID NOT NULL, qty INT NOT NULL,
  PRIMARY KEY (reservation_id, sku_id));
```

!!! success "Verify"
    The GRN API increases `on_hand` and writes one `stock_movement` row in the same transaction.

## Day 40 · Reserve / confirm / release

**Features:** platform / enabling work (no catalog feature)

```java title="application/ReserveStock.java"
@Transactional
public Reservation reserve(UUID checkoutId, UUID storeId, List<Line> lines) {
    var existing = reservations.findByCheckout(checkoutId);
    if (existing.isPresent()) return existing.get();                         // idempotent
    var sorted = lines.stream().sorted(comparing(Line::skuId)).toList();     // fixed lock order → no deadlocks
    var items = stock.lockForUpdate(storeId, sorted.stream().map(Line::skuId).toList()); // SELECT ... FOR UPDATE
    var shortages = new ArrayList<Shortage>();
    for (var l : sorted) {
        var item = items.get(l.skuId());
        if (item == null || item.available() < l.qty()) shortages.add(new Shortage(l.skuId(), item == null ? 0 : item.available()));
        else item.reserve(l.qty());
    }
    if (!shortages.isEmpty()) throw new OutOfStockException(shortages);       // → 409 listing every short item
    stock.saveAll(items.values());
    return reservations.save(Reservation.held(checkoutId, storeId, sorted, clock.instant().plus(Duration.ofMinutes(15))));  // backstop: checkout times out at 10 min
}
```

!!! success "Verify"
    Reserve → availability drops; release → availability is restored; reserving twice with the same checkoutId gives one reservation.

## Day 41 · Concurrency & expiry

**Features:** `CUS-055`

```java title="concurrency IT"
@Test void neverOversells() throws Exception {
    givenStock(SKU, 10);
    try (var pool = Executors.newVirtualThreadPerTaskExecutor()) {
        var results = IntStream.range(0, 100).mapToObj(i -> pool.submit(() -> tryReserve(UUID.randomUUID(), SKU, 1))).toList();
        int ok = 0;
        for (var f : results) if (f.get()) ok++;      // Future.get() throws checked exceptions: use a loop, not a lambda
        assertThat(ok).isEqualTo(10);
    }
    assertThat(stockOf(SKU).reserved()).isEqualTo(10);
}
```

```java title="sweeper"
@Scheduled(fixedDelay = 30_000)
void releaseExpired() { reservations.findExpired(clock.instant(), 200).forEach(r -> release.release(r.checkoutId(), "EXPIRED")); }
```

!!! success "Verify"
    The 100-thread test is green 10 runs in a row (`./gradlew test --rerun-tasks`).

## Day 42 · Inventory events & tests

**Features:** platform / enabling work (no catalog feature)

```java title="idempotent consumer"
@KafkaListener(topics = "grocery.order.order.cancelled.v1", groupId = "inventory")
@Transactional
public void onCancelled(ConsumerRecord<String, String> rec) {
    var evt = json.readValue(rec.value(), OrderCancelled.class);
    if (!processed.markIfNew(evt.eventId())) return;     // INSERT ... ON CONFLICT DO NOTHING → false if seen
    restock.restock(evt.checkoutId(), "ORDER_CANCELLED");  // stock was already confirmed (sold): on_hand += qty, RETURN movement
}
```

Publish `inventory.availability.changed` only when a SKU flips between in stock and out of stock, not on every unit.

!!! success "Verify"
    Sending the same `order.cancelled` twice releases the stock once.

## Day 43 · Cart model in Redis

**Features:** `CUS-071`, `CUS-076`, `CUS-077`

```java title="infrastructure/RedisCartRepository.java"
public void setQty(UUID userId, UUID skuId, int qty) {
    String key = "cart:" + userId;
    if (qty == 0) redis.opsForHash().delete(key, skuId.toString());
    else redis.opsForHash().put(key, skuId.toString(), Integer.toString(qty));
    redis.expire(key, Duration.ofDays(30));
}
```

```java title="domain/Cart.java"
public Cart set(UUID skuId, int qty, int maxPerSku) {
    if (qty < 0 || qty > maxPerSku) throw new DomainException("qty-limit", 422, "You can buy at most " + maxPerSku);
    if (qty > 0 && !items.containsKey(skuId) && items.size() >= MAX_LINES) throw new DomainException("cart-full", 422, "Cart is full");
    ...
}
```

Enable Redis persistence (AOF) in docker-compose: `command: redis-server --appendonly yes`.

!!! success "Verify"
    Add items, restart Redis, and the items are still there.

## Day 44 · Cart API with live price & stock

**Features:** `CUS-070`, `CUS-073`

```java title="application/ViewCart.java: parallel calls on virtual threads"
public CartView view(UUID userId, UUID storeId) {
    var cart = carts.get(userId);
    try (var scope = Executors.newVirtualThreadPerTaskExecutor()) {
        var quote = scope.submit(() -> pricing.quote(storeId, cart.lines()));
        var stock = scope.submit(() -> inventory.availability(storeId, cart.skuIds()));
        return CartView.of(cart, quote.get(2, SECONDS), stock.get(2, SECONDS));   // marks unavailable lines
    } catch (Exception e) { throw new DependencyException("cart-enrich", e); }
}
```

```java title="HTTP client to pricing (Spring 7 interface client)"
@HttpExchange("/api/v1/prices")
public interface PricingClient { @PostExchange("/quote") QuoteDto quote(@RequestBody QuoteRequest req); }
```

!!! success "Verify"
    `GET /api/v1/cart` shows ₹ totals, plus `available: false` on a SKU you set to zero stock.

## Day 45 · Guest cart merge & review

**Features:** `CUS-072`

```java
@Transactional
public void merge(String deviceId, UUID userId) {
    var guest = carts.get("guest:" + deviceId);
    var mine = carts.get(userId);
    guest.items().forEach((sku, qty) -> mine.set(sku, Math.min(mine.qty(sku) + qty, MAX_PER_SKU), MAX_PER_SKU));
    carts.save(userId, mine); carts.delete("guest:" + deviceId);
}
```

```bash title="end-to-end smoke script (scripts/smoke-cart.sh)"
TOKEN=$(./scripts/login.sh 9876543210)
STORE=$(curl -s "localhost:8080/api/v1/serviceability?lat=12.97&lng=77.59" | jq -r .storeId)
SKU=$(curl -s "localhost:8080/api/v1/products?q=milk&storeId=$STORE" | jq -r '.content[0].skus[0].id')
curl -s -X PUT -H "Authorization: Bearer $TOKEN" "localhost:8080/api/v1/cart/items/$SKU" -d '{"qty":2}' -H 'content-type: application/json'
curl -s -H "Authorization: Bearer $TOKEN" localhost:8080/api/v1/cart | jq .total
```

!!! success "Verify"
    🛒 The smoke script prints the correct total.
