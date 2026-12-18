# Week 33 · search-service

<div class="gp-banner" markdown>
**Search drives most revenue, so it gets its own service.** In the MVP, search runs inside catalog on
OpenSearch. This week moves it into `search-service`, which owns the index and ranking, and adds voice,
barcode, and image search.
</div>

| | |
|---|---|
| **Type** | New domain service (extracted from catalog) |
| **Service** | `search-service` |
| **Build** | Week 33 |
| **Owns** | the search index, synonyms, query rules, ranking, click and search logs |
| **Database** | OpenSearch (index) + PostgreSQL `search` (synonyms, rules) |
| **Depends on** | catalog, pricing, inventory, review-rating, promotion, seller (all through events) |
| **Jira epic** | `SVC-search` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| CUS-045 | Voice search | Given the search bar, when the customer taps the mic and says "do kilo atta", then the speech is turned into text on the device and the results match a typed search for "2 kg atta" |
| CUS-046 | Barcode scan to find a product | Given the camera, when the customer scans a pack's barcode, then the matching SKU opens; if it isn't sold, they can tap "Request this product" |
| CUS-047 | Image search ("photo of the pack") | Given a photo of a product pack, when the customer searches with it, then the 10 most similar SKUs in stock at their store are shown |

## Data model

```json title="OpenSearch index: sku-v2 (one document per store × SKU)"
{
  "skuId": "…", "productId": "…", "storeId": "…",
  "name": "Aashirvaad Whole Wheat Atta 5 kg", "brand": "Aashirvaad", "categoryPath": ["staples", "atta", "whole-wheat"],
  "packSize": {"value": 5, "unit": "kg"}, "barcode": "890…",
  "pricePaise": 24500, "mrpPaise": 29000, "inStock": true, "rating": 4.4, "sales30d": 610,
  "sponsored": false, "dealEndsAt": null, "imageVector": [0.012, …]
}
```

```sql title="search: V1__init.sql"
CREATE TABLE synonym (id UUID PRIMARY KEY, terms TEXT[] NOT NULL, locale TEXT NOT NULL DEFAULT 'en');   -- {atta, aata, gehun ka atta, wheat flour}
CREATE TABLE query_rule (id UUID PRIMARY KEY, pattern TEXT NOT NULL, action JSONB NOT NULL, active BOOLEAN NOT NULL);
```

## API

| Method & path | Caller | Purpose |
|---|---|---|
| `GET /api/v1/search?q=&storeId=&filters=&page=` | apps | Search with facets |
| `GET /api/v1/search/suggest?q=` | apps | Autocomplete |
| `GET /api/v1/search/barcode/{code}?storeId=` | apps | Barcode lookup |
| `POST /api/v1/search/image` | apps | Image search (multipart) |
| `POST /api/v1/search/events/click` | apps | Click tracking for ranking |

## Events

| Direction | Event | Why |
|---|---|---|
| Consumes | `catalog.product.published` / `updated` | Index the product |
| Consumes | `pricing.price.changed`, `inventory.availability.changed` | Keep price and stock fresh |
| Consumes | `review.rating.summary-changed`, `promotion.promotion.activated`, `seller.offer.updated` | Ranking signals |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### New service, new index
- Copy `service-template`; define the `sku-v2` mapping with analyzers for Indian spellings and units.
- Consumers for all the events above; a backfill job that reads catalog, pricing, and inventory APIs once.

<div class="gp-done" markdown>**Done when:** the new index holds every store × SKU, and a price change shows up in search within 5 seconds.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Query understanding & ranking
- Synonyms table, unit parsing ("1kg", "1 kg", "ek kilo"), brand detection; click tracking.
- Ranking: text score × (1 + popularity + rating) with sponsored slots labelled "Ad".

<div class="gp-done" markdown>**Done when:** an offline test set of 200 common queries scores at least as well as the MVP search on click position.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Switch traffic from catalog
- Gateway routes `/search/**` to search-service for 10% of users, compare zero-result rate and search-to-cart rate, then 100%.
- Remove the search code from catalog after a week at 100%.

<div class="gp-done" markdown>**Done when:** 100% of search traffic is on search-service with no rise in zero-result searches.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Voice & barcode
- Voice: on-device speech-to-text in Flutter (`speech_to_text`), Hindi and English; the text goes through normal search.
- Barcode: scanner in Flutter (`mobile_scanner`); exact lookup on the `barcode` field; "Request this product" if missing.

**Features:** CUS-045, CUS-046

<div class="gp-done" markdown>**Done when:** scanning a sold pack opens its page, and saying "do kilo atta" finds 2 kg atta.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Image search & release
- Image embeddings for every product image (a hosted vision model or an open-source one); k-NN search on `imageVector`, filtered to in-stock at the store.
- Release behind the `image-search` flag.

**Features:** CUS-047

<div class="gp-done" markdown>**Done when:** a photo of 10 test packs returns the right product in the top 3 for at least 8 of them.</div>
</div>

## Key code

```java title="application/SearchQuery.java"
var q = understanding.parse(raw);                 // "do kilo atta" → {text:"atta", size:2 kg}
return os.search(s -> s.index("sku-v2")
    .query(b -> b.bool(x -> x
        .must(m -> m.multiMatch(mm -> mm.query(q.text()).fields("name^3", "brand^2", "categoryPath").fuzziness("AUTO")))
        .filter(f -> f.term(t -> t.field("storeId").value(storeId)))
        .filter(f -> f.term(t -> t.field("inStock").value(true)))))
    .from(page * 20).size(20));
```

## Jira

Epic `SVC-search` · one story per feature · stories `SVC-search-T1` … `T5` with sub-tasks. Labels: `growth`,
`svc-search`, `week-33`, `sprint-17`.
