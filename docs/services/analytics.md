# Week 38 · analytics-service

<div class="gp-banner" markdown>
**Decide with data, without slowing down the services.** Every event streams into a separate analytics
store. Dashboards for GMV, orders, cancellations, and store performance read from there, and an A/B
testing framework lets the team prove a change works before rolling it out.
</div>

| | |
|---|---|
| **Type** | New domain service |
| **Service** | `analytics-service` |
| **Build** | Week 38 |
| **Owns** | the analytics store, metric definitions, dashboards, experiments and assignments |
| **Database** | ClickHouse (or S3 + Athena) for events; PostgreSQL `analytics` for metric and experiment definitions |
| **Depends on** | every service's Kafka events (read only) |
| **Jira epic** | `SVC-analytics` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| ADM-018 | Reports: sales, GMV, orders, cancellations | Given yesterday's events, when an admin opens reports, then GMV, orders, AOV, and cancellation rate by city, store, and category are shown, and they match the order service's totals within 0.1% |
| OPS-016 | Store performance dashboard (pick time, fill rate, SLA) | Given a store, when the manager opens the dashboard, then they see today's pick time, fill rate, on-time %, and orders per hour, refreshed every 5 minutes |
| PLT-013 | A/B testing | Given an experiment with 2 variants at 50/50, when users open the app, then each user always gets the same variant, exposures and conversions are logged, and the result page shows the difference with a confidence interval |

## Data model

```sql title="ClickHouse: events table"
CREATE TABLE events (
  event_id UUID, event_type LowCardinality(String), occurred_at DateTime64(3, 'UTC'),
  aggregate_id UUID, city LowCardinality(String), store_id UUID, user_id UUID,
  payload String                         -- JSON
) ENGINE = ReplacingMergeTree ORDER BY (event_type, occurred_at, event_id);   -- dedupes repeated events
```

```sql title="analytics: V1__init.sql (PostgreSQL)"
CREATE TABLE experiment (key TEXT PRIMARY KEY, variants JSONB NOT NULL,   -- [{"name":"control","weight":50},{"name":"reco","weight":50}]
  metric TEXT NOT NULL, status TEXT NOT NULL, starts_at TIMESTAMPTZ, ends_at TIMESTAMPTZ);
```

## API

| Method & path | Caller | Purpose |
|---|---|---|
| `GET /api/v1/admin/reports/{name}?from=&to=&groupBy=` | admin console | Sales, GMV, orders, cancellations |
| `GET /api/v1/stores/{id}/dashboard` | ops console | Store performance |
| `GET /api/v1/experiments/assignments` | apps, BFFs | The user's variant for each live experiment |
| `POST /api/v1/experiments/exposures` | apps | Log that a user saw a variant |

## Events

| Direction | Event | Why |
|---|---|---|
| Consumes | all `grocery.*` topics | Stream into the analytics store (Kafka Connect or a small consumer) |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### Event pipeline
- ClickHouse (or S3 + Athena) with the events table; a consumer (or Kafka Connect sink) for every `grocery.*` topic.
- Deduplicate by `event_id`; never query service databases for analytics.

<div class="gp-done" markdown>**Done when:** yesterday's order count in ClickHouse equals order-service's count exactly.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Business reports
- Metric definitions in one place (GMV = sum of item value of delivered orders, AOV, cancellation rate).
- Report API and Angular admin reports with filters and CSV export.

**Features:** ADM-018

<div class="gp-done" markdown>**Done when:** GMV for a test day matches a hand calculation from the orders table.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Store dashboard
- Pick time (placed → packed), fill rate (lines delivered / lines ordered), on-time %, orders per hour, per store.

**Features:** OPS-016

<div class="gp-done" markdown>**Done when:** the dashboard refreshes every 5 minutes and matches fulfillment's own numbers.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### A/B testing
- Deterministic assignment: hash(user id + experiment key) → bucket 0–99 → variant by weight.
- Exposure logging, and a result page: conversion per variant with a 95% confidence interval.

**Features:** PLT-013

<div class="gp-done" markdown>**Done when:** a user gets the same variant on every device and session, and the result page shows the reco experiment from Week 35.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Release
- Grafana or Angular dashboards for leadership; data retention and PII rules (no phone numbers in analytics).

<div class="gp-done" markdown>**Done when:** the weekly business review uses these dashboards instead of spreadsheets.</div>
</div>

## Key code

```java title="domain/Assignment.java"
static String variant(UUID userId, Experiment e) {
    int bucket = Math.floorMod(Hashing.murmur3_32_fixed().hashString(userId + ":" + e.key(), UTF_8).asInt(), 100);
    int acc = 0;
    for (var v : e.variants()) { acc += v.weight(); if (bucket < acc) return v.name(); }
    return e.variants().getFirst().name();
}
```

## Jira

Epic `SVC-analytics` · one story per feature · stories `SVC-analytics-T1` … `T5` with sub-tasks. Labels:
`growth`, `svc-analytics`, `week-38`, `sprint-19`.
