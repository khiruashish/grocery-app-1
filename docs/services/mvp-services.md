# MVP Services at a Glance

<div class="gp-banner" markdown>
The **12 services you launch with**, on one page. Nothing here changes them: each row links to the days in
the [Plan](../plan/index.md) and [Solution](../solution/index.md) tabs that build it, and to the Jira day
stories (`D-NNN`) in the [main backlog](../jira/index.md).
</div>

| Service | Owns | Database | Key APIs | Publishes | Plan | Solution | Jira |
|---|---|---|---|---|---|---|---|
| **api-gateway** | routing, JWT validation, rate limits, guest browsing | Redis | all `/api/v1/**` routes | — | [Day 24](../plan/phase-04-foundations.md) | [Day 24](../solution/phase-04-foundations.md) | `D-024` |
| **identity-service** | users, roles, addresses, OTP login | PostgreSQL | `POST /auth/otp`, `GET /users/me`, addresses | `identity.user.registered` | [Days 26–28](../plan/phase-05-core-services.md) | [Days 26–28](../solution/phase-05-core-services.md) | `D-026`–`D-028` |
| **catalog-service** | categories, brands, products, SKUs, images | PostgreSQL | `GET /products`, `GET /categories` | `catalog.product.published` / `updated` | [Days 29–32](../plan/phase-05-core-services.md) | [Days 29–32](../solution/phase-05-core-services.md) | `D-029`–`D-032` |
| **serviceability-service** | zones (PostGIS), dark stores, slots | PostgreSQL + PostGIS | `GET /serviceability`, `GET /slots` | — | [Days 33–35](../plan/phase-05-core-services.md) | [Days 33–35](../solution/phase-05-core-services.md) | `D-033`–`D-035` |
| **pricing-service** | MRP, selling price, GST, fees | PostgreSQL | `POST /prices/quote` | — (adds `pricing.price.changed` in Week 26) | [Days 36–38](../plan/phase-05-core-services.md) | [Days 36–38](../solution/phase-05-core-services.md) | `D-036`–`D-038` |
| **inventory-service** | stock, reservations, movements | PostgreSQL | `GET /availability`, `POST /reservations` | `inventory.availability.changed` | [Days 39–42](../plan/phase-05-core-services.md) | [Days 39–42](../solution/phase-05-core-services.md) | `D-039`–`D-042` |
| **cart-service** | carts, saved for later | Redis + PostgreSQL | `GET /cart`, `PUT /cart/items/{skuId}` | — | [Days 43–45](../plan/phase-05-core-services.md) | [Days 43–45](../solution/phase-05-core-services.md) | `D-043`–`D-045` |
| **payment-service** | intents, attempts, refunds, webhooks | PostgreSQL | `POST /payments/intents`, webhooks | `payment.payment.succeeded` / `failed` | [Days 46–49](../plan/phase-06-checkout-orders.md) | [Days 46–49](../solution/phase-06-checkout-orders.md) | `D-046`–`D-049` |
| **order-service** | orders, lines, status history | PostgreSQL | `GET /orders`, `POST /orders/{id}/cancel` | `order.order.placed` / `cancelled` / `status-changed` | [Days 50–53](../plan/phase-06-checkout-orders.md) | [Days 50–53](../solution/phase-06-checkout-orders.md) | `D-050`–`D-053` |
| **checkout-orchestrator** | the checkout saga | PostgreSQL | `POST /checkouts` | — | [Days 54–60](../plan/phase-06-checkout-orders.md) | [Days 54–60](../solution/phase-06-checkout-orders.md) | `D-054`–`D-060` |
| **delivery-service** | riders, tasks, live location | PostgreSQL + Redis | rider task APIs, `/track/{orderId}` | `delivery.task.assigned` / `picked-up` / `delivered` | [Days 61–65](../plan/phase-07-delivery-search.md) | [Days 61–65](../solution/phase-07-delivery-search.md) | `D-061`–`D-065` |
| **notification-service** | templates, notifications, device tokens | PostgreSQL | internal send API | — | [Days 66–67](../plan/phase-07-delivery-search.md) | [Days 66–67](../solution/phase-07-delivery-search.md) | `D-066`–`D-067` |

Search runs inside catalog on OpenSearch for the MVP (Days 68–70). It's extracted into its own
[search-service](search.md) in Week 33.

## What the growth phase adds to these services

Some **Later** features belong to MVP services. They're built in the growth themes, as additions; the
MVP build steps don't change.

| MVP service | Later features added | Where |
|---|---|---|
| identity | Email / magic-link login, Google & Apple sign-in, business accounts | [Platform & login](theme-platform.md), [B2B & ads](theme-b2b-ads.md) |
| api-gateway | Maintenance mode | [Platform & login](theme-platform.md) |
| catalog | CMS (banners, home layout, collections), request a product | [CMS & campaigns](theme-cms-campaigns.md), [Engagement](theme-engagement.md) |
| serviceability | "Not in your area" waitlist | [Engagement](theme-engagement.md) |
| pricing | Bulk quantity pricing | [B2B & ads](theme-b2b-ads.md) |
| cart | Wishlist, shopping lists | [Engagement](theme-engagement.md) |
| payment | Credit terms / pay by invoice | [B2B & ads](theme-b2b-ads.md) |
| checkout | Send as a gift | [Engagement](theme-engagement.md) |
| delivery | Rider onboarding, shifts, SOS | [Riders at scale](theme-riders.md) |
| notification | Back-in-stock, price-drop, campaigns, inbox, WhatsApp | [Engagement](theme-engagement.md), [CMS & campaigns](theme-cms-campaigns.md) |
