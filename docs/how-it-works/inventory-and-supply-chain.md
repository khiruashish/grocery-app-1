# Inventory & Supply Chain

<div class="gp-banner" markdown>
The app is the easy part. The hard part is having **the right item, fresh, on the right shelf, in the
right store** when the customer taps "Add". This page follows Priya's atta and milk back to where they
came from, and explains how stock is counted, held, and sold without ever selling the same pack twice.
</div>

## From factory and farm to the doorstep

```mermaid
flowchart LR
  F[Flour mill<br/>dairy<br/>farm] -->|truck, weekly| MW[Mother warehouse<br/>city-level, large]
  MW -->|van, daily| DS1[Dark store<br/>Koramangala]
  MW -->|van, daily| DS2[Dark store<br/>HSR Layout]
  F2[Dairy] -->|direct, every morning| DS1
  FARM[Farmers / collection centre] -->|sorting & grading| MW
  DS1 -->|rider, minutes| C((Priya))
```

| Stage | What happens | Example |
|---|---|---|
| **Sourcing** | Buy from brands, distributors, or directly from farmers | Atta bought from the mill's distributor on 30-day credit; bananas from a farmer collection centre |
| **Mother warehouse** | Receive in bulk, check quality, store, split into store-sized loads | 2,000 atta packs arrive on a truck |
| **Transfer to dark stores** | A daily van tops up each store based on what it sold | Koramangala gets 24 packs on Monday night |
| **Direct store delivery** | Very short-life items skip the warehouse | Milk arrives from the dairy at 5 am every day |
| **Last mile** | Rider to the customer | Priya's bag, 1.8 km |

The middle stage, warehouse to store, is called the **middle mile**. The last stage is the **last mile**.
Marketplaces also have a **first mile**: picking up parcels from sellers' shops.

## Receiving stock: GRN and putaway

When the van arrives at the dark store at 11 pm:

1. **Check against the purchase order or transfer note.** Expected 24 atta, received 24. Expected 60
   bananas (kg), received 58 kg, 3 kg bruised: accept 55 kg, reject 3.
2. **Record a GRN** (Goods Receipt Note). This is the moment stock enters the system: `on_hand` for atta
   at this store goes up by 24.
3. **Putaway.** Each item goes to a fixed shelf location ("bin"), for example `A5-03` (aisle 5, rack A,
   shelf 3). The system knows the bin, which is how the pick list can send the picker straight there.

## How stock is counted: on hand, reserved, available

Every SKU in every store has a few numbers. This is the most important idea in inventory:

| Number | Meaning | Atta at Koramangala |
|---|---|---|
| **On hand** | Physically on the shelf | 12 |
| **Reserved** | Held for checkouts that haven't finished | 3 |
| **Available** = on hand − reserved | What the app can still sell | **9** |

Follow one pack through Priya's order:

| Moment | On hand | Reserved | Available |
|---|---|---|---|
| Before checkout | 12 | 2 | 10 |
| Priya taps **Proceed to pay** (reserve 1) | 12 | 3 | 9 |
| Payment succeeds, order confirmed (sold) | 11 | 2 | 9 |
| *If she hadn't paid within 10 minutes* (release) | 12 | 2 | 10 |

!!! danger "The overselling problem"
    Two customers tap **Pay** for the last pack at the same millisecond. If both read "available = 1",
    both get it, and one will get a cancellation call. The fix is to **lock the row** while reserving, and
    to have the database itself refuse `reserved > on_hand`. The playbook's
    [inventory migration](../blueprint/database-design.md#a-first-flyway-migration-inventory) does both.

## Every change is a movement

Stock numbers are never just overwritten. Every change is recorded as a **stock movement**, like a bank
statement:

| Time | Movement | Qty | On hand after |
|---|---|---|---|
| Mon 23:10 | GRN (transfer from warehouse) | +24 | 30 |
| Tue 09:00–19:00 | SALE (many orders) | −18 | 12 |
| Tue 19:12 | SALE (Priya's order) | −1 | 11 |
| Tue 22:00 | ADJUST_DAMAGED (torn pack) | −1 | 10 |
| Wed 07:00 | CYCLE_COUNT correction (found 9) | −1 | 9 |

If the shelf and the system disagree, the movement history shows where it went wrong.

## Perishables: the hardest part of groceries

Milk lasts 2–3 days, bananas about 4, spinach 1–2. A grocery business lives or dies on wastage.

- **FEFO** (first expiry, first out): pickers are sent to the batch with the **earliest expiry**, not the
  newest. The system tracks expiry per batch.
- **Minimum shelf life on delivery:** e.g. never deliver milk with less than 1 day left.
- **Markdowns:** reduce the price of items close to expiry ("₹10 off, best before tomorrow") rather than
  throwing them away.
- **Write-offs:** whatever expires is recorded as `ADJUST_EXPIRED`, so wastage shows up in the reports.

## Replenishment: deciding what to send tomorrow

Every night, the system decides what each store needs:

> **Reorder amount** = forecast sales for the next cover period + safety stock − (on hand + already on the way)

**Example:** Koramangala sells about 20 atta packs a day. The next van comes in 1 day, safety stock is 8
(for a busy day), on hand is 9, nothing is on the way:

> 20 + 8 − (9 + 0) = **19 packs** go on tonight's van.

The forecast starts simple (average of the same weekday over the last 4 weeks) and improves later with
weather, festivals (Diwali, Ramzan, Pongal), and promotions. A good forecast is the difference between
empty shelves and rotting stock.

## Counting and shrinkage

Stock goes missing: damage, theft, mis-picks, wrong putaway. Stores run **cycle counts**: every day, count
a few bins, so every item is counted every couple of weeks without closing the store. The gap between
system and shelf is called **shrinkage**, and it's tracked as a % of sales.

## Substitutions

If a picker can't find an item, the order rules decide what happens: **refund the line**, **substitute**
an equivalent (same product, bigger size at the same price) if the customer allowed it, or **call the
customer**. Decide these rules before launch.

**In this playbook:** inventory-service (Days 39–42) owns stock, reservations, and movements. Warehouse and
fulfilment (pick/pack) become their own service after launch.
