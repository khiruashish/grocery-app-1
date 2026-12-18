# Week 24 · returns-service

<div class="gp-banner" markdown>
**Missing items, damaged items, wrong items, and returns.** For groceries most claims are refunded without
collecting the item; for marketplace parcels the item comes back first. Either way, the refund is always
the **net amount the customer paid for that line**, never the list price.
</div>

| | |
|---|---|
| **Type** | New domain service |
| **Service** | `returns-service` |
| **Build** | Week 24 |
| **Owns** | return requests, claims, evidence photos, return pickups, refund decisions |
| **Database** | PostgreSQL `returns` + S3 (photos) |
| **Depends on** | order (lines and net amounts), payment (refunds), wallet-ledger (refund to wallet), delivery (pickups) |
| **Jira epic** | `SVC-returns` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| CUS-123 | Report a missing / damaged / wrong item | Given a delivered order less than 48 hours old, when the customer reports one damaged item with a photo, then a claim is created and, within the auto-approve limit, refunded at once |
| CUS-130 | Return / replacement request with a photo | Given a returnable item inside its return window, when the customer requests a return with a reason and photo, then a pickup task is created and the refund waits for the quality check |
| CUS-131 | Refund to the original method or to the wallet | Given an approved claim, when the customer chooses "wallet", then the net line amount reaches the wallet instantly; if they choose "original method", a gateway refund is created |

## Data model

```sql title="returns: V1__init.sql"
CREATE TABLE return_request (
  id UUID PRIMARY KEY, order_id UUID NOT NULL, user_id UUID NOT NULL,
  kind TEXT NOT NULL,              -- CLAIM (no pickup) or RETURN (pickup) or REPLACEMENT
  reason TEXT NOT NULL,            -- MISSING, DAMAGED, WRONG_ITEM, EXPIRED, NOT_AS_DESCRIBED, CHANGED_MIND
  status TEXT NOT NULL,            -- REQUESTED, APPROVED, PICKUP_SCHEDULED, RECEIVED, QC_PASSED, QC_FAILED, REFUNDED, REJECTED
  refund_to TEXT NOT NULL,         -- WALLET or ORIGINAL
  refund_paise BIGINT, decided_by TEXT, version BIGINT NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(), updated_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE return_line (return_id UUID REFERENCES return_request(id), order_line_id UUID NOT NULL,
  qty INT NOT NULL CHECK (qty > 0), net_unit_paise BIGINT NOT NULL, PRIMARY KEY (return_id, order_line_id));
CREATE TABLE evidence (id UUID PRIMARY KEY, return_id UUID REFERENCES return_request(id), s3_key TEXT NOT NULL);
```

## API

| Method & path | Caller | Purpose |
|---|---|---|
| `POST /api/v1/orders/{id}/returns` | apps | Create a claim or return (lines, reason, photos, refund choice) |
| `POST /api/v1/returns/{id}/photos` | apps | Get a pre-signed S3 upload URL |
| `GET /api/v1/returns/{id}` | apps | Status and refund |
| `POST /api/v1/admin/returns/{id}/decide` | support / ops | Approve or reject with a note |
| `POST /internal/returns/{id}/qc` | fulfillment | Record the quality check result |

## Events

| Direction | Event | Why |
|---|---|---|
| Publishes | `returns.return.approved` | Payment or ledger refunds; settlement reverses seller payouts |
| Publishes | `returns.return.pickup-requested` | Delivery creates a reverse pickup task |
| Consumes | `delivery.task.delivered` (reverse task) | Item received at the store or warehouse |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### Schema & return policy rules
- Migration above; policy per category: claim window (e.g. 48 h for fresh), return window (e.g. 7 days for parcels), non-returnable items.
- Refund amount = net unit price (after the line's discount share) × quantity.

<div class="gp-done" markdown>**Done when:** unit tests cover every policy rule, and a claim for one of Priya's bananas computes ₹7.35.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Claims with photos & auto-approval
- Create claim, upload photos to S3 by pre-signed URL, auto-approve under a limit (e.g. ≤ ₹200 and fewer than 3 claims in 30 days).
- Everything else goes to the support queue.

**Features:** CUS-123

<div class="gp-done" markdown>**Done when:** a small damaged-item claim is refunded within a minute with no human involved.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Returns with pickup & quality check
- RETURN requests publish `pickup-requested`; delivery creates a reverse task; QC result decides the refund.
- Replacement: on approval, create a zero-value replacement order through checkout's internal API.

**Features:** CUS-130

<div class="gp-done" markdown>**Done when:** a parcel return moves REQUESTED → PICKUP_SCHEDULED → RECEIVED → QC_PASSED → REFUNDED in an IT.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Refund routing
- WALLET: post a ledger entry (instant). ORIGINAL: call payment's refund API; partial refunds supported.
- Idempotent by return id, so a retry never refunds twice.

**Features:** CUS-131

<div class="gp-done" markdown>**Done when:** replaying the approval event 3 times produces exactly one refund.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Screens & release
- Flutter "Report an issue" flow with camera; admin return queue with photos and decide buttons.
- Fraud guard: claim rate per user on the admin screen. Release behind the `returns` flag.

<div class="gp-done" markdown>**Done when:** a support agent can approve a claim from the console in under 30 seconds.</div>
</div>

## Key code

```java title="domain/RefundAmount.java"
static long refundPaise(OrderLine line, int qty) {
    long netLine = line.unitPricePaise() * line.quantity() - line.discountSharePaise();   // what was actually paid
    return Math.round((double) netLine * qty / line.quantity());
}
```

## Jira

Epic `SVC-returns` · one story per feature · stories `SVC-returns-T1` … `T5` with sub-tasks. Labels:
`growth`, `svc-returns`, `week-24`, `sprint-12`.
