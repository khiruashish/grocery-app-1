# Week 35 · recommendation-service

<div class="gp-banner" markdown>
**Bigger baskets through better suggestions.** Personalised home rails, what's trending nearby, substitutes
when something is out of stock, and "frequently bought together". Start with simple statistics; add
machine learning only once those work.
</div>

| | |
|---|---|
| **Type** | New domain service |
| **Service** | `recommendation-service` |
| **Build** | Week 35 |
| **Owns** | co-purchase tables, trending scores, user affinity profiles, substitute mappings |
| **Database** | PostgreSQL `reco` (+ pgvector later) + Redis (precomputed rails) |
| **Depends on** | order and catalog events; inventory (filter out-of-stock); analytics (offline jobs) |
| **Jira epic** | `SVC-recommendation` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| CUS-035 | Personalised recommendations on home | Given a customer with past orders, when they open home, then a "Picked for you" rail shows in-stock items from categories they buy, excluding items already in the cart |
| CUS-036 | Trending / bestsellers near you | Given a store, when any customer opens home, then "Trending near you" shows the store's top sellers over the last 24 hours, refreshed every 15 minutes |
| CUS-057 | Similar products / substitutes when out of stock | Given an out-of-stock product page, when the customer opens it, then up to 6 in-stock substitutes of the same category and similar size are shown |
| CUS-058 | Frequently bought together | Given a product page or cart, when the customer views it, then items often bought with it in the last 90 days at that city are shown, with "Add all" |

## Data model

```sql title="reco: V1__init.sql"
CREATE TABLE co_purchase (city TEXT NOT NULL, sku_a UUID NOT NULL, sku_b UUID NOT NULL, together INT NOT NULL,
  lift REAL NOT NULL, PRIMARY KEY (city, sku_a, sku_b));
CREATE TABLE trending (store_id UUID NOT NULL, sku_id UUID NOT NULL, score REAL NOT NULL, computed_at TIMESTAMPTZ NOT NULL,
  PRIMARY KEY (store_id, sku_id));
CREATE TABLE user_affinity (user_id UUID NOT NULL, category_id UUID NOT NULL, score REAL NOT NULL,
  PRIMARY KEY (user_id, category_id));
CREATE TABLE substitute (sku_id UUID NOT NULL, substitute_sku_id UUID NOT NULL, rank SMALLINT NOT NULL,
  PRIMARY KEY (sku_id, substitute_sku_id));
```

## API

| Method & path | Caller | Purpose |
|---|---|---|
| `GET /api/v1/reco/home?storeId=` | apps, bff-mobile | Rails: picked for you, trending, buy again |
| `GET /api/v1/reco/products/{skuId}/fbt` | apps | Frequently bought together |
| `GET /api/v1/reco/products/{skuId}/substitutes?storeId=` | apps, fulfillment | Substitutes (also used by pickers) |

## Events

| Direction | Event | Why |
|---|---|---|
| Consumes | `order.order.placed` | Update co-purchase counts and user affinity |
| Consumes | `inventory.availability.changed` | Drop out-of-stock items from rails |
| Consumes | `catalog.product.published` | New products get substitutes by category and size |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### Schema & co-purchase job
- Migration above; nightly job computes pairs bought together in the last 90 days per city, with lift.
- Precompute the top 10 per SKU into Redis.

**Features:** CUS-058

<div class="gp-done" markdown>**Done when:** "milk" returns bread and eggs in its top 5 on seeded test data.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Trending near you
- Every 15 minutes: score = recent sales with time decay per store; filter in stock.

**Features:** CUS-036

<div class="gp-done" markdown>**Done when:** a burst of orders for one SKU moves it into the store's trending rail within 15 minutes.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Substitutes
- Rule-based first: same leaf category, similar pack size (±25%), similar price, ranked by sales.
- Used by product pages and by fulfillment's substitution flow.

**Features:** CUS-057

<div class="gp-done" markdown>**Done when:** an out-of-stock 1 L toned milk shows other 1 L toned milks first.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Personalised home
- User affinity per category from past orders (time-decayed); "Picked for you" = top in-stock items in their top categories, minus the cart.
- A/B test against a non-personalised rail using the analytics experiment framework.

**Features:** CUS-035

<div class="gp-done" markdown>**Done when:** the A/B test is running, and both arms log impressions and add-to-carts.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Screens & release
- Flutter home rails, product-page FBT strip with "Add all", substitute strip on out-of-stock pages.
- Release behind the `reco` flag; check rail click-through after a week.

<div class="gp-done" markdown>**Done when:** rails render in under 100 ms from Redis on staging, and every rail item is in stock.</div>
</div>

## Key code

```sql title="co-purchase with lift (nightly)"
WITH baskets AS (SELECT order_id, city, sku_id FROM order_lines_90d)
SELECT a.city, a.sku_id AS sku_a, b.sku_id AS sku_b, count(*) AS together,
       count(*)::real * (SELECT count(DISTINCT order_id) FROM baskets) / (pa.n * pb.n) AS lift
  FROM baskets a JOIN baskets b ON a.order_id = b.order_id AND a.sku_id <> b.sku_id
  JOIN sku_order_counts pa ON pa.sku_id = a.sku_id JOIN sku_order_counts pb ON pb.sku_id = b.sku_id
 GROUP BY a.city, a.sku_id, b.sku_id, pa.n, pb.n HAVING count(*) >= 20;
```

Lift > 1 means "bought together more often than chance". It keeps universal items like milk from
appearing next to everything.

## Jira

Epic `SVC-recommendation` · one story per feature · stories `SVC-recommendation-T1` … `T5` with sub-tasks.
Labels: `growth`, `svc-recommendation`, `week-35`, `sprint-18`.
