# Week 26 · Engagement

<div class="gp-banner" markdown>
**Bring customers back.** Wishlists and shopping lists, "notify me" for out-of-stock items and price drops,
recently viewed, referrals, "request a product", gifting, and a waitlist for areas you don't serve yet.
Each feature extends an MVP service; none needs a new service.
</div>

| | |
|---|---|
| **Type** | Growth theme (extends MVP services) |
| **Service** | `cart-service`, `notification-service`, `catalog-service`, `serviceability-service`, `checkout-orchestrator`, `promotion-service` |
| **Build** | Week 26 |
| **Owns** | nothing new; adds lists, alerts, referrals, and waitlists to existing services |
| **Database** | the owning services' databases (new migrations only) |
| **Depends on** | inventory and pricing events; promotion (referral rewards) |
| **Jira epic** | `TH-engagement` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| CUS-062 | Wishlist / favourites | Given a product, when the customer taps the heart, then it's saved to their favourites on all devices |
| CUS-063 | Shopping lists (e.g. "monthly ration") with one-tap add-all | Given a list of 15 items, when the customer taps "Add all", then every in-stock item goes into the cart and out-of-stock ones are listed |
| CUS-034 | Recently viewed products | Given a customer who viewed 5 products, when they open home, then a "Recently viewed" rail shows them, newest first (stored by the app until recommendation-service takes it over in Week 35) |
| CUS-056 | "Notify me when back in stock" | Given an out-of-stock SKU, when the customer taps "Notify me" and it comes back in stock at their store, then they get one push within 5 minutes |
| CUS-064 | Price-drop alerts | Given a wishlisted SKU, when its price drops by 5% or more, then the customer gets at most one alert per SKU per day |
| CUS-049 | "Request a product" when it isn't sold | Given a search with no results, when the customer requests the product, then the request is stored with their store and counted for the category team |
| CUS-016 | Referral code: invite friends, both get a reward | Given a referral code, when a new customer signs up with it and their first order is delivered, then both get the reward once, and self-referral on the same device is blocked |
| CUS-088 | Send as a gift / deliver to someone else | Given checkout, when the customer marks "gift" and enters the recipient's name, phone, and address, then the rider contacts the recipient, the bag has no invoice, and an optional message is printed |
| CUS-023 | "We're not in your area yet — notify me" waitlist | Given an unserviceable location, when the customer joins the waitlist, then their point is stored, and they're notified when a zone covering it opens |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### Wishlist, lists & recently viewed
- cart-service: `favourite` and `shopping_list` tables (new migration), "Add all" through the cart API.
- Apps keep recently viewed locally (last 20) and render the rail.

**Features:** CUS-062, CUS-063, CUS-034

<div class="gp-done" markdown>**Done when:** a list's "Add all" fills the cart and reports out-of-stock items.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Back-in-stock & price-drop alerts
- notification-service: `alert_subscription` table; consume `inventory.availability.changed` and `pricing.price.changed` (pricing starts publishing it this week through its outbox).
- Throttle: at most one alert per user per SKU per day.

**Features:** CUS-056, CUS-064

<div class="gp-done" markdown>**Done when:** restocking a SKU sends one push to each subscriber within 5 minutes, and a second price drop the same day sends nothing.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Request a product & waitlist
- catalog: `product_request` table with counts per store and category; console report.
- serviceability: `waitlist` table with the point; when a new zone is published, notify everyone inside it.

**Features:** CUS-049, CUS-023

<div class="gp-done" markdown>**Done when:** publishing a new zone notifies waitlisted users whose point falls inside it.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Referrals
- promotion-service: referral codes per user; reward both sides on the referee's first delivered order; block same device and same phone.

**Features:** CUS-016

<div class="gp-done" markdown>**Done when:** a referral rewards both users once, and a self-referral from the same device gets nothing.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Gifting & release
- checkout: gift flag, recipient details, gift message; the invoice goes to the buyer, not into the bag.
- Release all features behind their own flags.

**Features:** CUS-088

<div class="gp-done" markdown>**Done when:** a gift order is delivered to the recipient with the message, and the buyer receives the invoice.</div>
</div>

## Jira

Epic `TH-engagement` · one story per feature · stories `TH-engagement-T1` … `T5` with sub-tasks. Labels:
`growth`, `svc-cart`, `svc-notification`, `svc-catalog`, `week-26`, `sprint-13`.
