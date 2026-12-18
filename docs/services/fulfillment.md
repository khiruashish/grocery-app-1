# Week 30 · fulfillment-service

<div class="gp-banner" markdown>
**Everything that happens inside the store or warehouse.** Bin locations, putaway, batches with expiry
dates (FEFO), cycle counts, reorder alerts, picking with substitutions, quality checks, loose items by
weight, batched deliveries, and surge mode. More stores and more orders need this to run smoothly.
</div>

| | |
|---|---|
| **Type** | New domain service |
| **Service** | `fulfillment-service` |
| **Build** | Week 30 |
| **Owns** | bins, lots (batches with expiry), pick tasks, pick lists, QC results, substitution requests |
| **Database** | PostgreSQL `fulfillment` |
| **Depends on** | inventory (stock movements), order (orders and status), delivery (handover), pricing (weighed items), serviceability (surge) |
| **Jira epic** | `SVC-fulfillment` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| OPS-002 | Putaway and bin locations | Given a GRN, when staff scan each item to a bin, then the system knows the bin, and pick lists send pickers to it |
| OPS-004 | Batch / lot and expiry tracking (FEFO) | Given two lots of milk with different expiry dates, when a picker picks milk, then they are told to pick from the earliest-expiring lot that still meets the minimum shelf life |
| OPS-005 | Cycle counts | Given a daily count plan, when staff count the assigned bins, then differences post stock adjustments with a reason, and repeated differences are flagged |
| OPS-006 | Low-stock and reorder alerts | Given a SKU below its reorder point at a store, when the nightly job runs, then a reorder suggestion appears with the quantity from the replenishment formula |
| OPS-010 | Quality check before dispatch | Given a packed order, when QC scans the bag, then every line is checked, and an order failing QC goes back to picking |
| CUS-120 | Approve or reject item substitutions during picking | Given an out-of-stock item, when the picker proposes a substitute, then the customer gets 2 minutes to approve; with no answer, the line is refunded |
| CUS-119 | Add items to a placed order (before packing) | Given a CONFIRMED order not yet in PACKING, when the customer adds an item, then it is reserved, paid as a top-up, and added to the pick list |
| CUS-067 | Loose items sold by weight (approximate weight, final price adjusted) | Given bananas sold as "about 1 kg at ₹49", when the picker weighs 1.04 kg, then the final price follows the configured rule (fixed price, or adjusted within ±10% with a partial refund or top-up) |
| RID-016 | Batched delivery (2–3 orders in one trip) | Given two ready orders whose drops are close, when both can still arrive on time, then one rider gets both, in drop order |
| OPS-014 | Surge / rain mode (longer ETA, higher fee, pause instant delivery) | Given a store manager turns on rain mode, when customers open the app, then the ETA is longer, the surge fee applies, and instant delivery can be paused |

## Data model

```sql title="fulfillment: V1__init.sql"
CREATE TABLE bin (id UUID PRIMARY KEY, store_id UUID NOT NULL, code TEXT NOT NULL, zone TEXT NOT NULL,   -- AMBIENT, CHILLED, FROZEN, FRESH
  walk_order INT NOT NULL, UNIQUE (store_id, code));
CREATE TABLE lot (id UUID PRIMARY KEY, store_id UUID NOT NULL, sku_id UUID NOT NULL, bin_id UUID REFERENCES bin(id),
  batch_no TEXT, expires_on DATE, qty INT NOT NULL CHECK (qty >= 0), received_at TIMESTAMPTZ NOT NULL);
CREATE INDEX ix_lot_fefo ON lot (store_id, sku_id, expires_on) WHERE qty > 0;
CREATE TABLE pick_task (id UUID PRIMARY KEY, order_id UUID UNIQUE NOT NULL, store_id UUID NOT NULL,
  status TEXT NOT NULL, picker_id UUID, started_at TIMESTAMPTZ, packed_at TIMESTAMPTZ);
CREATE TABLE pick_line (task_id UUID REFERENCES pick_task(id), sku_id UUID NOT NULL, lot_id UUID, qty INT NOT NULL,
  picked_qty INT, weight_grams INT, status TEXT NOT NULL, PRIMARY KEY (task_id, sku_id));
CREATE TABLE substitution (id UUID PRIMARY KEY, task_id UUID NOT NULL, from_sku UUID NOT NULL, to_sku UUID NOT NULL,
  status TEXT NOT NULL, expires_at TIMESTAMPTZ NOT NULL);
CREATE TABLE cycle_count (id UUID PRIMARY KEY, store_id UUID NOT NULL, bin_id UUID NOT NULL, expected INT NOT NULL,
  counted INT, counted_by UUID, counted_at TIMESTAMPTZ);
```

## API

| Method & path | Caller | Purpose |
|---|---|---|
| `POST /api/v1/stores/{id}/putaway` | store handheld | Scan item → bin, create or top up a lot |
| `GET /api/v1/stores/{id}/pick-tasks/next` · `POST /pick-tasks/{id}/lines/{sku}` | store handheld | Pick by walk order, record weight |
| `POST /api/v1/pick-tasks/{id}/substitutions` · customer `POST …/{id}/decision` | handheld, apps | Propose and approve substitutes |
| `POST /api/v1/pick-tasks/{id}/qc` | store handheld | QC pass or fail |
| `POST /api/v1/orders/{id}/items` | apps | Add to order before packing |
| `GET /api/v1/stores/{id}/cycle-counts/today` · `POST …` | store handheld | Daily counts |
| `PUT /api/v1/admin/stores/{id}/mode` | ops console | Surge / rain mode |

## Events

| Direction | Event | Why |
|---|---|---|
| Publishes | `fulfillment.pick.packed` | Order moves to READY_FOR_PICKUP; delivery assigns a rider |
| Publishes | `fulfillment.line.adjusted` | Payment refunds or tops up weighed and substituted lines |
| Publishes | `fulfillment.store.mode-changed` | Serviceability and pricing apply surge |
| Consumes | `order.order.placed` | Create the pick task |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### Bins, putaway & lots
- Bins per store with a walk order; putaway by scanning item then bin; lots with batch and expiry.
- GRN in inventory now also creates lots here (consume the movement event).

**Features:** OPS-002, OPS-004

<div class="gp-done" markdown>**Done when:** two lots of milk with different expiry dates exist and the FEFO query returns the earlier one first.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Pick tasks, weighing & QC
- Pick task per order; lines sorted by bin walk order and FEFO lot; weighed lines record grams and the price rule.
- QC scan before dispatch; fail sends the task back to picking.

**Features:** CUS-067, OPS-010

<div class="gp-done" markdown>**Done when:** a weighed banana line at 1.04 kg produces the configured price adjustment event, and a failed QC returns the task to picking.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Substitutions & add to order
- Substitution request with a 2-minute timeout (default: refund the line); push to the customer.
- Add items before PACKING: reserve, top-up payment, append pick lines.

**Features:** CUS-120, CUS-119

<div class="gp-done" markdown>**Done when:** an unanswered substitution refunds the line after 2 minutes, and an add-to-order after PACKING returns 409.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Cycle counts, reorder alerts & surge mode
- Daily count plan so every bin is counted every 2 weeks; differences post `ADJUST` movements to inventory.
- Nightly reorder suggestions from the replenishment formula; store mode (normal, surge, rain, paused).

**Features:** OPS-005, OPS-006, OPS-014

<div class="gp-done" markdown>**Done when:** a count difference posts an adjustment with a reason, and rain mode changes the app's ETA within a minute.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Batched delivery & release
- When two orders are packed within a few minutes and their drops are close, offer one rider both, in drop order, if both still meet their promise.
- Store handheld app (Flutter) screens; release store by store behind the `fulfillment` flag.

**Features:** RID-016

<div class="gp-done" markdown>**Done when:** a simulation of 200 orders shows batched trips never break a delivery promise.</div>
</div>

## Key code

```sql title="FEFO pick query"
SELECT id, bin_id, qty FROM lot
 WHERE store_id = :store AND sku_id = :sku AND qty > 0
   AND (expires_on IS NULL OR expires_on >= current_date + :minShelfDays)   -- never deliver nearly-expired stock
 ORDER BY expires_on NULLS LAST, received_at
 LIMIT 3 FOR UPDATE SKIP LOCKED;
```

## Jira

Epic `SVC-fulfillment` · one story per feature · stories `SVC-fulfillment-T1` … `T5` with sub-tasks.
Labels: `growth`, `svc-fulfillment`, `week-30`, `sprint-15`.
