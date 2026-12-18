# Week 41 · BFFs: bff-web, bff-mobile, bff-admin

<div class="gp-banner" markdown>
**One API per kind of app.** A backend-for-frontend combines several service calls into one response shaped
for one screen. The mobile home screen goes from 8 calls to 1, which matters on a slow 4G connection.
BFFs own **no data**: they only call services and combine the answers.
</div>

| | |
|---|---|
| **Type** | Edge (3 services) |
| **Service** | `bff-web`, `bff-mobile`, `bff-admin` |
| **Build** | Week 41 |
| **Owns** | nothing (no database); screen-shaped endpoints and short-lived caches |
| **Database** | none (Redis cache only) |
| **Depends on** | the services each screen needs; the gateway routes app traffic to its BFF |
| **Jira epic** | `SVC-bff` |

## Features

No catalog IDs; these are **proposed** platform features (`NEW-BFF-…`).

| ID | Feature | Acceptance criteria |
|---|---|---|
| NEW-BFF-01 | Mobile screen APIs (home, product page, cart) | Given the Flutter app, when it opens home, then one call returns banners, rails, deals, and the cart badge, in under 300 ms at p95 |
| NEW-BFF-02 | Web screen APIs with server-side rendering support | Given the Angular site, when a product page is rendered on the server, then one call returns everything the page needs, including SEO fields |
| NEW-BFF-03 | Admin aggregation | Given the admin console order screen, when it opens an order, then one call returns the order, payment, delivery, fulfillment, and support tickets together |
| NEW-BFF-04 | Partial failure | Given one downstream service is slow or down, when a screen is requested, then the BFF returns the rest of the screen with that section marked unavailable, instead of an error |

## Example: mobile home in one call

```mermaid
sequenceDiagram
  participant App as Flutter app
  participant BFF as bff-mobile
  App->>BFF: GET /mobile/home?storeId=…
  par in parallel
    BFF->>CMS: home layout (catalog CMS)
    BFF->>RECO: rails
    BFF->>PROMO: deals
    BFF->>CART: cart count
    BFF->>LOY: tier & membership
  end
  BFF-->>App: one JSON shaped for the home screen
```

## API

| BFF | Endpoints (examples) |
|---|---|
| bff-mobile | `GET /mobile/home`, `GET /mobile/products/{slug}`, `GET /mobile/cart`, `GET /mobile/orders/{id}` |
| bff-web | `GET /web/home`, `GET /web/products/{slug}` (SEO fields), `GET /web/category/{slug}` |
| bff-admin | `GET /admin/orders/{id}/360`, `GET /admin/stores/{id}/live` |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### BFF template
- A `bff-template` from `service-template` without a database: virtual-thread HTTP clients, timeouts, circuit breakers, JWT pass-through.
- Structured concurrency to call services in parallel.

**Features:** NEW-BFF-04

<div class="gp-done" markdown>**Done when:** with one downstream service stopped, the template's demo endpoint returns 200 with that section marked unavailable.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### bff-mobile
- Home, product page, cart, and order screens; response shapes agreed with the Flutter team; ETag caching.

**Features:** NEW-BFF-01

<div class="gp-done" markdown>**Done when:** the home screen makes 1 call instead of 8, and p95 latency is under 300 ms on staging.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### bff-web
- Home, category, and product endpoints with SEO fields for Angular server-side rendering.

**Features:** NEW-BFF-02

<div class="gp-done" markdown>**Done when:** a server-rendered product page needs exactly one backend call.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### bff-admin
- Order 360 view and live store view for the console; role checks stay in the services.

**Features:** NEW-BFF-03

<div class="gp-done" markdown>**Done when:** the order screen in the console loads in one call and shows tickets and refunds next to the order.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Switch the apps
- Gateway routes `/mobile/**`, `/web/**`, `/admin/**` to the BFFs; apps move screen by screen behind flags; old direct calls stay working until every app version in use has moved.

<div class="gp-done" markdown>**Done when:** the newest app versions use only BFF endpoints for the migrated screens, and older versions still work.</div>
</div>

## Key code

```java title="HomeEndpoint.java (bff-mobile)"
@GetMapping("/mobile/home")
HomeScreen home(@AuthenticationPrincipal Jwt jwt, @RequestParam UUID storeId) throws Exception {
    try (var scope = StructuredTaskScope.open(Joiner.awaitAll())) {        // structured concurrency (a preview API in Java 25: --enable-preview)
        var layout = scope.fork(() -> cms.home(storeId));
        var rails  = scope.fork(() -> reco.home(jwt, storeId));
        var deals  = scope.fork(() -> promo.offers(storeId));
        var cart   = scope.fork(() -> carts.count(jwt));
        scope.join();
        return HomeScreen.of(layout, rails, deals, cart);                  // a failed subtask → section marked unavailable
    }
}
```

## Jira

Epic `SVC-bff` · one story per proposed feature · stories `SVC-bff-T1` … `T5` with sub-tasks. Labels:
`growth`, `svc-bff`, `week-41`, `sprint-21`.
