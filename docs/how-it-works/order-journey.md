# The Life of an Order

<div class="gp-banner" markdown>
This page follows **Priya's order** from the moment she opens the app to the moment she rates the
delivery. Each step names the part of the system that does the work, so you can see why each
microservice exists. Times are for a quick commerce order; a scheduled order has the same steps with
longer gaps.
</div>

## The whole journey on one screen

```mermaid
sequenceDiagram
  autonumber
  actor Priya
  participant App
  participant Platform
  participant Store as Dark store
  actor Rider
  Priya->>App: Opens the app
  App->>Platform: Where is she? Which store serves her?
  Platform-->>App: Koramangala store, 10-min delivery
  Priya->>App: Searches, adds 5 items, applies coupon
  App->>Platform: Checkout: hold stock, price, create payment
  Priya->>App: Pays ₹451 by UPI
  Platform->>Store: New order: pick these 5 items
  Store->>Store: Pick, pack, seal
  Platform->>Rider: Task: collect bag, deliver to Priya
  Rider->>Priya: Hands over bag after OTP
  Priya->>App: Rates the delivery
```

## Step by step

### 1. Open the app: "Can you deliver here?" (0:00)

The app sends Priya's GPS location (or her saved address). The platform checks it against **delivery
zones**: polygons drawn on a map around each dark store.

- Her point falls inside the **Koramangala store's** zone, so that store's stock and prices apply.
- The store is open, has riders, and isn't overloaded, so the promise is **"10 minutes"**.
- If she were outside every zone, the app would say *"We don't deliver here yet"*.

**Owner:** serviceability-service. See [Delivery & returns](delivery-and-returns.md#serviceability-can-we-deliver-here).

!!! info "Why location comes first"
    In quick commerce, **every store has its own stock**. Milk can be in stock in Koramangala and sold out
    in HSR Layout 3 km away. Until you know the store, you can't show what's available.

### 2. Browse and search (0:00–2:00)

Priya taps the search bar and types "atta". The search engine returns atta brands available **at her
store**, ranked by relevance, popularity, and margin, with sponsored results marked "Ad".
Each product card shows the **selling price**, the crossed-out **MRP**, and the pack size.

**Owners:** catalog-service (what the product is), search (finding it), inventory (is it in stock here),
pricing (what it costs). See [Catalog & search](catalog-and-search.md).

### 3. Add to cart (2:00–3:00)

Each tap on **Add** updates her cart on the server, so the cart is the same on her phone and laptop.
Adding to cart **does not hold the stock**. If 20 people add the last pack of atta, all 20 can see it in
their carts, and only the first to check out gets it.

The cart shows a **bill preview**: items ₹501, delivery free above ₹199, coupon −₹50, total ₹451.

**Owners:** cart-service, pricing-service.

### 4. Checkout: the moment of truth (3:00–3:05)

Priya taps **Proceed to pay**. In under a second, the platform runs a fixed sequence of steps called a
**saga**:

| Step | What happens | If it fails |
|---|---|---|
| Validate | Address still in zone, store open, cart within limits (max 5 per item) | Show the error |
| **Reserve stock** | Inventory holds 2 milk, 1 atta, 1 banana, 1 dishwash for this checkout | "Only 1 left": ask her to change the cart |
| Reserve slot | For scheduled delivery, book a slot | Offer another slot |
| **Price** | Recalculate the exact bill from current prices | "Prices changed": show the new total |
| Create payment | Ask the payment gateway for a payment request of ₹451 | Release stock, show "try again" |

Stock is held for **10 minutes**. If she doesn't pay by then, the hold is released and someone else can
buy it.

**Owner:** checkout-orchestrator. See [System design · Checkout saga](../blueprint/system-design.md#4-checkout-saga-the-hardest-flow).

### 5. Pay (3:05–3:30)

The app opens her UPI app with the ₹451 request. She enters her UPI PIN. Her bank debits her account, and
the payment gateway tells the platform **"paid"** through a server-to-server message called a
**webhook**.

The platform trusts the **webhook**, not the phone. The phone might lose signal right after paying; the
webhook still arrives.

**Owner:** payment-service. See [Pricing, tax & payments](pricing-tax-and-payments.md#how-a-upi-payment-moves-money).

### 6. Order created (3:30)

The checkout saga continues: it **creates the order**, **confirms the stock** (the held units are now
sold), and marks the order **CONFIRMED**. Priya sees *"Order GR-2612-004211 confirmed. Arriving in 10
minutes."* and gets a push notification.

The order stores **copies** of the product names, prices, and her address. If the atta price changes
tomorrow, her invoice must not change.

**Owner:** order-service. Events: `order.placed` → notification-service, delivery-service.

### 7. Pick and pack (3:30–6:30)

At the dark store, the order appears on a picker's handheld device as a **pick list**, sorted in the
order of the aisles so the picker walks one loop:

1. Aisle 2, rack B: dishwash liquid ×1 → scan barcode ✓
2. Aisle 5, rack A: atta 5 kg ×1 → scan ✓
3. Chiller: toned milk ×2 → scan ✓ (checks expiry date: oldest first)
4. Fresh section: bananas ~1 kg → weigh: 1.04 kg ✓

The packer puts the milk in an insulated pouch, seals the bag, and prints a label with the order number
and a QR code. The order moves to **READY_FOR_PICKUP**.

**Owners:** order-service (status), inventory (stock movements). See
[Inventory & supply chain](inventory-and-supply-chain.md).

### 8. Rider assignment and delivery (6:30–11:00)

The system picks a rider who is **at or near the store and free**, and sends them a task. The rider
scans the bag's QR code (proving they have the right bag), and the order becomes **OUT_FOR_DELIVERY**.
Priya watches the rider's dot move on a map.

At her door, the rider asks for a **4-digit OTP** shown in Priya's app. Entering it proves the right
person received the order. Status: **DELIVERED**.

**Owners:** delivery-service, notification-service. See [Delivery & returns](delivery-and-returns.md).

### 9. After delivery (11:00 onward)

- Priya gets a **GST invoice** in the app.
- She rates the delivery 5 stars.
- She finds one banana squashed and taps **Report an issue** → about ₹7.35 (her net price for one of ~6 bananas) goes back to her UPI account
  (or instantly to her app wallet). See [Returns & refunds](delivery-and-returns.md#returns-and-refunds).
- Behind the scenes: analytics records the order, the supplier's sales report updates, and the
  "buy again" list now shows atta.

## The order's status through all of this

```mermaid
stateDiagram-v2
  [*] --> PLACED: paid (3:30)
  PLACED --> CONFIRMED: stock confirmed
  CONFIRMED --> PACKING: picker starts (3:35)
  PACKING --> READY_FOR_PICKUP: bag sealed (6:30)
  READY_FOR_PICKUP --> OUT_FOR_DELIVERY: rider scans bag (7:00)
  OUT_FOR_DELIVERY --> DELIVERED: OTP verified (11:00)
  DELIVERED --> [*]
```

## What could go wrong, and what happens then

| Problem | What the system does |
|---|---|
| She double-taps **Pay** | The second request carries the same **idempotency key**, so it returns the same checkout instead of charging twice |
| Payment fails (wrong PIN) | The checkout waits; she can retry within the 10 minutes. After that, stock is released |
| Money is debited but the webhook is late | A **reconciliation job** asks the gateway every few minutes about pending payments |
| Paid, but order creation crashes | The saga **refunds** her automatically and releases the stock |
| Picker finds the milk damaged | Item marked unavailable; she's told and refunded for that line, or offered a substitute |
| No rider free | The store shows a longer delivery time **before** checkout, or stops taking orders for a few minutes |
| She isn't home | Status **UNDELIVERED**; the rider returns the bag; perishables are written off or restocked |
