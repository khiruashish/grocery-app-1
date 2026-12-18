# Week 24 · review-rating-service

<div class="gp-banner" markdown>
**Ratings and reviews build trust.** Customers rate products, deliveries, and riders; they ask and answer
questions; moderators keep it clean. Only verified buyers can review a product.
</div>

| | |
|---|---|
| **Type** | New domain service |
| **Service** | `review-rating-service` |
| **Build** | Week 24 |
| **Owns** | reviews, review photos, product Q&A, delivery and rider ratings, moderation queue |
| **Database** | PostgreSQL `review` + S3 (photos) |
| **Depends on** | order (verified purchase), catalog (product ids), delivery (rider ids) |
| **Jira epic** | `SVC-review-rating` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| CUS-059 | Ratings and reviews with photos | Given a customer who received a SKU, when they submit 1–5 stars, text, and up to 3 photos, then the review shows on the product after moderation and the product's average updates |
| CUS-060 | Product questions and answers | Given a product page, when a customer asks a question, then verified buyers are invited to answer and answers show after moderation |
| CUS-122 | Rate the delivery and the rider | Given a delivered order, when the customer rates delivery 1–5 with optional tags ("late", "polite"), then the rating is stored once per order |
| RID-017 | Rider ratings | Given a rider with delivered orders, when they open their profile, then they see their average rating over the last 30 days, without customer names |
| ADM-016 | Review moderation | Given a review with a phone number or abusive words, when it is submitted, then it is held for moderation; a moderator can approve or reject with a reason |

## Data model

```sql title="review: V1__init.sql"
CREATE TABLE review (id UUID PRIMARY KEY, product_id UUID NOT NULL, sku_id UUID, user_id UUID NOT NULL, order_id UUID NOT NULL,
  stars SMALLINT NOT NULL CHECK (stars BETWEEN 1 AND 5), title TEXT, body TEXT,
  status TEXT NOT NULL,            -- PENDING, PUBLISHED, REJECTED
  helpful_count INT NOT NULL DEFAULT 0, created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (product_id, user_id));
CREATE TABLE review_photo (review_id UUID REFERENCES review(id), s3_key TEXT NOT NULL);
CREATE TABLE product_rating_summary (product_id UUID PRIMARY KEY, count INT NOT NULL, sum_stars BIGINT NOT NULL,
  histogram INT[] NOT NULL DEFAULT '{0,0,0,0,0}');
CREATE TABLE question (id UUID PRIMARY KEY, product_id UUID NOT NULL, user_id UUID NOT NULL, body TEXT NOT NULL, status TEXT NOT NULL);
CREATE TABLE answer (id UUID PRIMARY KEY, question_id UUID REFERENCES question(id), user_id UUID NOT NULL, body TEXT NOT NULL, status TEXT NOT NULL);
CREATE TABLE delivery_rating (order_id UUID PRIMARY KEY, rider_id UUID NOT NULL, stars SMALLINT NOT NULL, tags TEXT[]);
```

## API

| Method & path | Caller | Purpose |
|---|---|---|
| `POST /api/v1/products/{id}/reviews` · `GET` | apps | Write and read reviews (sorted: most helpful, newest) |
| `POST /api/v1/products/{id}/questions` · `/questions/{id}/answers` | apps | Q&A |
| `POST /api/v1/orders/{id}/delivery-rating` | apps | Rate delivery and rider |
| `GET /api/v1/riders/me/rating` | rider app | Rider's own rating |
| `GET /api/v1/admin/moderation` · `POST …/{id}/decide` | admin console | Moderation queue |

## Events

| Direction | Event | Why |
|---|---|---|
| Publishes | `review.rating.summary-changed` | Search and catalog show stars and use them in ranking |
| Publishes | `review.delivery.rated` | Delivery and analytics track rider quality |
| Consumes | `delivery.task.delivered` | Unlock reviews for those SKUs; prompt for a delivery rating |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### Schema & verified-buyer rule
- Migration above; consume `delivery.task.delivered` to record which user received which SKUs.
- A review is only accepted from a user who received the product.

<div class="gp-done" markdown>**Done when:** a review from a user who never bought the product returns 403.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Reviews, photos & summaries
- Create and list reviews; photos by pre-signed S3 URL; summary row updated in the same transaction.
- Publish `review.rating.summary-changed` via the outbox.

**Features:** CUS-059

<div class="gp-done" markdown>**Done when:** the product page shows the right average and histogram after 3 reviews.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Q&A and delivery ratings
- Questions and answers with verified-buyer answers marked.
- Delivery rating once per order; rider average over 30 days, names hidden.

**Features:** CUS-060, CUS-122, RID-017

<div class="gp-done" markdown>**Done when:** a second rating for the same order is rejected, and the rider app shows the 30-day average.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Moderation
- Automatic checks: phone numbers, links, banned words, profanity → hold for review.
- Admin queue with approve / reject and a reason; rejected text is never shown.

**Features:** ADM-016

<div class="gp-done" markdown>**Done when:** a review containing a phone number lands in the queue instead of the product page.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Screens & release
- Flutter: stars on product cards, review list, write-review flow, delivery-rating prompt; Angular moderation screen.
- Release behind the `reviews` flag.

<div class="gp-done" markdown>**Done when:** a customer can review a delivered product and see it published after approval, end to end on staging.</div>
</div>

## Key code

```java title="application/ReviewPolicy.java"
if (!purchases.hasReceived(userId, productId))
    throw new DomainException("not-a-verified-buyer", 403, "Only customers who received this product can review it");
if (moderation.needsReview(body)) review.hold(); else review.publish();
```

## Jira

Epic `SVC-review-rating` · one story per feature · stories `SVC-review-rating-T1` … `T5` with sub-tasks.
Labels: `growth`, `svc-review-rating`, `week-24`, `sprint-12`.
