# Week 34 · subscription-service

<div class="gp-banner" markdown>
**Milk at the door every morning without opening the app.** Customers subscribe to daily or weekly items,
pay from a prepaid balance, and pause for holidays. Every night at 10 pm the service creates tomorrow's
orders.
</div>

| | |
|---|---|
| **Type** | New domain service |
| **Service** | `subscription-service` |
| **Build** | Week 34 |
| **Owns** | subscriptions, schedules, skips and pauses, the nightly order run |
| **Database** | PostgreSQL `subscription` |
| **Depends on** | checkout (creates orders), wallet-ledger (prepaid balance), serviceability (morning slot), notification |
| **Jira epic** | `SVC-subscription` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| CUS-140 | Daily subscriptions (milk, bread, eggs) with a morning slot | Given a customer subscribes to 1 L milk daily for the 6–8 am slot, when the 10 pm run happens, then tomorrow's order is created with that slot, and they are notified |
| CUS-141 | Vacation mode: pause or skip deliveries | Given a subscription, when the customer pauses from the 10th to the 15th or skips one date, then no orders are created for those dates, and changes made before 9 pm apply to tomorrow |
| CUS-142 | Prepaid subscription balance | Given a prepaid balance of ₹200 and a ₹54 daily order, when the run happens, then ₹54 is charged from the balance; when it can't cover tomorrow, the customer is reminded and the day is skipped if still short |

## Data model

```sql title="subscription: V1__init.sql"
CREATE TABLE subscription (id UUID PRIMARY KEY, user_id UUID NOT NULL, address_id UUID NOT NULL, store_id UUID NOT NULL,
  sku_id UUID NOT NULL, qty INT NOT NULL CHECK (qty BETWEEN 1 AND 10),
  frequency TEXT NOT NULL,         -- DAILY, ALTERNATE, WEEKDAYS, CUSTOM
  days_of_week SMALLINT[], slot TEXT NOT NULL, starts_on DATE NOT NULL, ends_on DATE,
  status TEXT NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE pause (subscription_id UUID REFERENCES subscription(id), from_date DATE NOT NULL, to_date DATE NOT NULL);
CREATE TABLE run_item (subscription_id UUID NOT NULL, delivery_date DATE NOT NULL,
  status TEXT NOT NULL,            -- CREATED, SKIPPED_PAUSE, SKIPPED_BALANCE, SKIPPED_STOCK
  order_id UUID, PRIMARY KEY (subscription_id, delivery_date));
```

## API

| Method & path | Caller | Purpose |
|---|---|---|
| `POST /api/v1/subscriptions` · `GET` · `PATCH /{id}` | apps | Create, list, change quantity or slot |
| `POST /api/v1/subscriptions/{id}/pauses` · `/skips` | apps | Vacation mode and single-day skips |
| `GET /api/v1/subscriptions/calendar?month=` | apps | Calendar of upcoming and past deliveries |
| `POST /internal/subscriptions/run?date=` | scheduler | The nightly run |

## Events

| Direction | Event | Why |
|---|---|---|
| Publishes | `subscription.run.completed` | Ops sees tomorrow's subscription volume per store |
| Consumes | `order.order.cancelled` | Mark the run item so it isn't retried |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### Schema & schedule rules
- Migration above; `isDue(subscription, date)` for every frequency, honouring pauses.
- Unit tests for month ends, leap years, and pauses that start tomorrow.

<div class="gp-done" markdown>**Done when:** schedule tests pass for every frequency across a full year.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Subscribe & the nightly run
- Subscribe with a morning slot; the 10 pm run creates orders through checkout's internal API with slot capacity reserved in advance.
- The run is idempotent per (subscription, date), so a re-run never creates a second order.

**Features:** CUS-140

<div class="gp-done" markdown>**Done when:** running the job twice for the same date creates each order once.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Pause, skip & calendar
- Pauses and skips with a 9 pm cut-off for tomorrow; calendar API.

**Features:** CUS-141

<div class="gp-done" markdown>**Done when:** a skip made at 8:59 pm applies to tomorrow, and one made at 9:01 pm applies from the day after.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Prepaid balance
- A `SUBSCRIPTION_BALANCE` account per customer in the ledger; top up by UPI; the run charges it.
- Low-balance reminder at 6 pm; skip with status SKIPPED_BALANCE if still short at 10 pm.

**Features:** CUS-142

<div class="gp-done" markdown>**Done when:** a balance that can't cover tomorrow triggers a reminder and then a skip, and never goes negative.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Screens & release
- Flutter: subscribe button on eligible products, subscription list, calendar, pause sheet, balance top-up.
- Pilot in one store for 2 weeks behind the `subscriptions` flag.

<div class="gp-done" markdown>**Done when:** pilot customers receive morning deliveries for 7 days with no missed or double orders.</div>
</div>

## Key code

```java title="domain/Schedule.java"
boolean isDue(Subscription s, LocalDate d) {
    if (d.isBefore(s.startsOn()) || (s.endsOn() != null && d.isAfter(s.endsOn()))) return false;
    if (s.pauses().stream().anyMatch(p -> !d.isBefore(p.from()) && !d.isAfter(p.to()))) return false;
    return switch (s.frequency()) {
        case DAILY -> true;
        case ALTERNATE -> ChronoUnit.DAYS.between(s.startsOn(), d) % 2 == 0;
        case WEEKDAYS -> d.getDayOfWeek().getValue() <= 5;
        case CUSTOM -> s.daysOfWeek().contains(d.getDayOfWeek().getValue());
    };
}
```

## Jira

Epic `SVC-subscription` · one story per feature · stories `SVC-subscription-T1` … `T5` with sub-tasks.
Labels: `growth`, `svc-subscription`, `week-34`, `sprint-17`.
