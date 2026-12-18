# Phase 5 · Core Services (Days 26–45)

<div class="gp-banner" markdown>
**Goal:** a logged-in customer can see products available at *their* store, with correct prices, and fill
a cart. **Every service starts as a copy of `service-template`.** Each service's last day covers its
tests, security rules, and Docker image.
</div>

## identity-service (Days 26–28)

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>26</span>

### Identity schema & user registration
- Copy the template to `identity-service` and add a Flyway migration for `app_user`, `role`, `user_role`, `address`, and `otp_challenge`.
- Registration use case: create a Keycloak user, then the local user (and roll back the Keycloak user if the second step fails).

<div class="gp-done" markdown>**Done when:** a user row and a Keycloak user are created in one request, idempotently.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>27</span>

### Mobile OTP login
- `POST /auth/otp` sends an OTP (log it locally, use a real SMS provider later). Rate-limit in Redis: at most 3 per 10 minutes.
- `POST /auth/otp/verify` exchanges the OTP for tokens (via Keycloak token exchange or a custom authenticator).

<div class="gp-done" markdown>**Done when:** OTP login returns a JWT; the 6th wrong attempt is blocked.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>28</span>

### Profile, addresses & tests
- `GET/PUT /users/me`; CRUD for addresses with lat/lng; set a default address.
- Publish `identity.user.registered` through the outbox.
- Delivery instructions and a contactless flag per address; consent records (terms, privacy, marketing); active sessions and log-out-everywhere.

<div class="gp-done" markdown>**Done when:** unit, slice, and Testcontainers tests pass, and the role matrix is enforced.</div>
</div>

## catalog-service (Days 29–32)

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>29</span>

### Catalog schema
- Migrations for `category` (tree), `brand`, `product` (JSONB attributes), `sku`, and `product_image`.
- Seed script with real grocery categories: fruits & vegetables, dairy, staples, snacks, household.

<div class="gp-done" markdown>**Done when:** the migration runs and the seed loads 100 products in 5 categories.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>30</span>

### Admin catalog APIs
- Create/update/publish products and SKUs (ADMIN only), with validation and slug generation.
- Domain rules: a product can't be published without a SKU and an image.

<div class="gp-done" markdown>**Done when:** an admin can create a product with 2 pack sizes through the API.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>31</span>

### Images & customer browse APIs
- Image upload to S3/MinIO with presigned URLs and generated thumbnails.
- `GET /categories`, `GET /products?categoryId=`, `GET /products/{slug}`, cached in Redis.

<div class="gp-done" markdown>**Done when:** the browse APIs respond in under 100 ms (p95) locally.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>32</span>

### Catalog events & tests
- Publish `catalog.product.published` and `catalog.product.updated`.
- Contract tests for the browse API; ArchUnit stays green.

<div class="gp-done" markdown>**Done when:** publishing a product emits an event that is visible in Kafka.</div>
</div>

## serviceability-service (Days 33–35)

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>33</span>

### Dark stores & zones with PostGIS
- `dark_store`, and `service_zone` with a `geometry(Polygon, 4326)` column.
- Admin API to upload a zone polygon as GeoJSON.

<div class="gp-done" markdown>**Done when:** the migration runs with a GIST index and 2 sample zones.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>34</span>

### Location → store resolution
- `GET /serviceability?lat=&lng=` uses `ST_Covers` to find the store and the delivery modes it offers (instant / slotted).
- Cache results by geohash in Redis.

<div class="gp-done" markdown>**Done when:** a point inside zone A resolves to store A; a point outside returns 'not serviceable'.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>35</span>

### Delivery slots & capacity
- `delivery_slot` and `slot_capacity` per store; `GET /slots?storeId=&date=`.
- Reserve and release slot capacity (this step is called by checkout later).

<div class="gp-done" markdown>**Done when:** booking a full slot fails with 409, including under concurrent requests.</div>
</div>

## pricing-service (Days 36–38)

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>36</span>

### Pricing schema
- `price` (per SKU, per store or zone, MRP and selling price), `tax_category`, `sku_tax`, and `fee_rule` (delivery fee, small-cart fee).

<div class="gp-done" markdown>**Done when:** seeded prices exist for every seeded SKU.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>37</span>

### Price & GST engine (pure domain)
- Pure domain code with no Spring: line total → discount → taxable value → CGST/SGST → fees → grand total, all as `long` paise.
- Free delivery above a threshold (e.g. ₹199).

<div class="gp-done" markdown>**Done when:** 50+ unit tests cover rounding, GST splits, and fee thresholds.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>38</span>

### Quote API & tests
- `POST /prices/quote` takes a cart and an address and returns a line-by-line breakdown.
- Admin price update publishes `pricing.price.changed`.

<div class="gp-done" markdown>**Done when:** the same input always gives the same quote (idempotent `finalize`).</div>
</div>

## inventory-service (Days 39–42)

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>39</span>

### Inventory schema
- `stock_item` (store × SKU), `reservation`, `reservation_line`, `stock_movement` (an audit ledger).
- Admin: receive stock and adjust stock.

<div class="gp-done" markdown>**Done when:** the migration includes the `reserved <= on_hand` CHECK.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>40</span>

### Reserve / confirm / release
- `POST /reservations` locks rows (`SELECT … FOR UPDATE`, ordered by sku_id to avoid deadlocks) and increments `reserved`.
- Confirm (called by checkout's CONFIRM step: `reserved` and `on_hand` both drop, and a SALE movement is written) and release (on checkout failure or timeout).

<div class="gp-done" markdown>**Done when:** a reservation holds stock and releasing it restores availability.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>41</span>

### Concurrency & expiry
- A scheduled sweeper releases expired reservations (15-minute TTL). It is a backstop: checkout times out after 10 minutes and releases stock itself (BR-06).
- `GET /availability?storeId=&skuIds=` for the product pages.

<div class="gp-done" markdown>**Done when:** a test with 100 threads buying the last 10 units never oversells.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>42</span>

### Inventory events & tests
- Publish `inventory.availability.changed` (in-stock ↔ out-of-stock transitions only).
- Consume `order.cancelled` idempotently and put the stock back (a RETURN movement). Inventory does not consume `order.placed`: checkout already confirmed the stock.

<div class="gp-done" markdown>**Done when:** consuming `order.cancelled` returns stock exactly once.</div>
</div>

## cart-service (Days 43–45)

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>43</span>

### Cart model in Redis
- Store the cart as a Redis hash `cart:{userId}` with a 30-day TTL, plus `saved_item` in PostgreSQL.
- Rules: max quantity per SKU, max lines per cart.

<div class="gp-done" markdown>**Done when:** cart items survive a service restart (Redis persistence configured).</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>44</span>

### Cart API with live price & stock
- `GET /cart` enriches items with the price (pricing quote) and stock (inventory availability), calling both in parallel on virtual threads.
- `PUT /cart/items/{skuId}` and `DELETE /cart/items/{skuId}`.

<div class="gp-done" markdown>**Done when:** the cart shows ₹ totals from pricing and marks out-of-stock items.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>45</span>

### Guest cart merge & review 🛒
- Merge the guest cart (keyed by device id) into the user's cart on login.
- **Review:** an end-to-end script across identity → serviceability → catalog → cart.

<div class="gp-done" markdown>**Done when:** 🛒 **browse and cart work:** log in → find milk → add 2 → see the correct total.</div>
</div>

