# Delivery & Returns

<div class="gp-banner" markdown>
Delivery is where the promise is kept or broken. This page covers deciding **whether** you can deliver,
**when**, getting the bag **picked, packed, and to the door**, and what happens when something has to come
back.
</div>

## Serviceability: can we deliver here?

Before showing a single product, the platform answers: *can this address be served, from which store,
and how fast?*

| Approach | How it works | Used for |
|---|---|---|
| **Pincode list** | A table: pincode → warehouse, delivery days | Scheduled and marketplace delivery (2–5 days) |
| **Polygons on a map** | Each dark store has a zone drawn on a map; check if the customer's GPS point is inside | Quick commerce (10–30 minutes) |
| **Distance / travel time** | Is the address within X km or Y minutes' ride of a store? | Quick commerce, often combined with polygons |

Pincodes are too coarse for 10-minute delivery: one pincode can be 5 km across. That's why quick commerce
uses **polygons** (stored with PostGIS in this playbook).

**Example:** Priya's point (12.935° N, 77.624° E) is inside the Koramangala store's polygon, 1.8 km away.
The store has 3 free riders and 6 orders waiting to be packed, so the app promises **10 minutes**. At 8 pm
on a rainy Friday, the same store might say **25 minutes**, or stop accepting orders for a while. The
promise is recalculated all the time from **store load** and **rider availability**.

## Slots vs instant

| | Slot delivery (BigBasket scheduled) | Instant delivery (quick commerce) |
|---|---|---|
| Customer chooses | A 2-hour window, e.g. "Tomorrow 7–9 am" | Nothing: "now" |
| Capacity | Each slot has a limit (orders or vans); when full, it closes | Riders and packers on shift right now |
| Planning | Orders are known hours ahead, so routes can be planned | Decide in seconds |
| Rider trip | One van, 15–25 drops on a planned route | One rider, 1 (sometimes 2) orders |

Slot capacity is a resource like stock: **reserve** a slot at checkout and **release** it if payment fails.
The checkout saga does this (the RESERVE_SLOT step).

## Inside the dark store: pick, pack, dispatch

```mermaid
flowchart LR
  O[Order confirmed] --> PL[Pick list<br/>sorted by aisle]
  PL --> P[Picker walks one loop,<br/>scans each item]
  P --> Q[Quality check<br/>expiry, damage]
  Q --> K[Pack<br/>cold items insulated,<br/>heavy at the bottom]
  K --> L[Seal + label<br/>QR code]
  L --> D[Dispatch shelf]
```

- **Pick lists** follow the store layout, so the picker never walks back.
- **Scanning** every item stops wrong-item mistakes (a 1 kg pack instead of 5 kg).
- **Batch picking:** in a large warehouse, one picker picks for 10 orders at once into 10 crates; in a dark
  store, single-order picking is usually faster.
- Targets: a good dark store picks and packs a typical order in **about 2–3 minutes**.

## Assigning a rider

When the bag is nearly ready, the system chooses a rider. It considers:

1. **Distance** to the store (riders at the store come first).
2. **Is the rider free**, or about to finish a delivery nearby?
3. **Batching:** two orders going the same way can share one trip if both still arrive on time.
4. **Fairness:** spread orders so every rider earns.
5. **Vehicle:** a 20 kg rice order may need a bigger bike or two riders.

The rider app gets a loud alert, the rider accepts, scans the bag's QR code at the store, and rides.

## Tracking and handover

- The rider app sends its GPS location every few seconds. The customer app shows the rider's dot and an
  updated arrival time. (Only the latest position is kept in fast memory, Redis; older points are
  thrown away or stored for analytics.)
- At the door, the rider enters the customer's **4-digit OTP**. This proves delivery to the right person
  and protects against "I never got it" fraud.
- For **COD**, the rider collects cash or shows a UPI QR code on their phone.

## Rider pay

Riders are usually paid **per order**, plus distance, plus incentives (peak hours, rain, weekly targets).
Their pay is the biggest single cost per order (see [unit economics](business-models.md#unit-economics-does-one-order-make-money)).
The platform improves it by raising **orders per rider per hour**, not by cutting pay per order.

## Marketplace parcels: first, middle, last mile

Flipkart and Amazon also deliver parcels from sellers anywhere in India over 1–5 days:

```mermaid
flowchart LR
  S[Seller's shop<br/>Jaipur] -->|first mile:<br/>pickup van| H1[Sort centre<br/>Jaipur]
  H1 -->|middle mile:<br/>truck or air| H2[Sort centre<br/>Bengaluru]
  H2 --> DH[Delivery hub<br/>Koramangala]
  DH -->|last mile:<br/>delivery agent| C((Customer))
```

Each scan along the way ("Picked up", "Reached Bengaluru hub", "Out for delivery") is a tracking event the
customer sees. Sellers can instead store stock in the **platform's warehouses** ("Fulfilled by Amazon",
Flipkart's fulfilment service), which skips the first mile and allows faster delivery.

## Returns and refunds

Groceries and parcels handle returns very differently.

| | Groceries | Marketplace parcels |
|---|---|---|
| Typical problems | Damaged, expired, missing, wrong item | Wrong size, defective, not as described, changed mind |
| What happens | Report in the app with a photo; refund **without** collecting the item | Return request → pickup → quality check at the warehouse → refund |
| Speed | Minutes | Days |
| Why | Collecting one squashed banana costs more than the banana | The item has resale value |

**How much to refund?** Refund what the customer **actually paid** for that item, after the coupon share.
For Priya's banana:

> Bananas net paid: ₹49.00 − ₹4.89 (coupon share) = ₹44.11 for ~6 bananas
> One banana ≈ ₹44.11 ÷ 6 ≈ **₹7.35**

This is why the coupon must be split per line at the time of the order (see
[Priya's bill](pricing-tax-and-payments.md#priyas-bill)). If you refunded the full ₹49 for the whole
bunch, the coupon would be given away twice.

### Cancellations

| When | Rule (illustrative) |
|---|---|
| Before packing starts | Free cancellation; full refund; stock goes back on the shelf |
| After packing | Not allowed in quick commerce (it's on its way in minutes) |
| Marketplace, before shipping | Allowed; seller is told not to ship |
| Marketplace, after shipping | Refuse at the door or return after delivery |

### Fraud to watch for

- Repeated "item missing" claims from the same account → limit auto-refunds, ask for photos.
- COD orders refused at the door again and again → turn off COD for that account.
- Coupon abuse with many new accounts on one device → one coupon per device and phone number.

**In this playbook:** serviceability-service (Days 33–35), delivery-service (Days 61–65), returns and
support after launch.
