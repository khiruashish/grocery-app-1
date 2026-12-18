# Week 36 · loyalty-service

<div class="gp-banner" markdown>
**Reasons to come back.** A paid membership with free delivery and extra discounts, points that customers
earn and spend, tiers with badges, and scratch cards. Points are money-like, so they live in a second
double-entry ledger.
</div>

| | |
|---|---|
| **Type** | New domain service |
| **Service** | `loyalty-service` |
| **Build** | Week 36 |
| **Owns** | membership plans and memberships, points accounts and postings, tiers, reward campaigns, scratch cards |
| **Database** | PostgreSQL `loyalty` |
| **Depends on** | order (earn on delivery), pricing and promotion (membership benefits), wallet-ledger (scratch-card cash), payment (membership fee) |
| **Jira epic** | `SVC-loyalty` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| CUS-143 | Membership plan (free delivery, extra discounts) | Given a customer buys a 3-month membership, when they check out, then delivery is free on every order and member prices apply, until the end date |
| CUS-144 | Loyalty points: earn and redeem | Given 1 point per ₹100 delivered, when a ₹451 order is delivered, then 4 points are earned; when the customer redeems 100 points, ₹10 comes off the next order |
| CUS-145 | Tiers and badges | Given tier thresholds by spend in the last 6 months, when a customer crosses Silver, then their tier and badge update and Silver benefits apply from the next order |
| CUS-146 | Scratch cards / gamified rewards | Given a campaign "scratch card on orders ≥ ₹300", when a qualifying order is delivered, then a card appears; scratching reveals a reward from the campaign's budgeted odds, credited once |

## Data model

```sql title="loyalty: V1__init.sql"
CREATE TABLE membership_plan (id UUID PRIMARY KEY, name TEXT NOT NULL, price_paise BIGINT NOT NULL, months INT NOT NULL,
  benefits JSONB NOT NULL);       -- {"freeDelivery":true,"extraDiscountBps":300}
CREATE TABLE membership (user_id UUID NOT NULL, plan_id UUID NOT NULL REFERENCES membership_plan(id),
  starts_on DATE NOT NULL, ends_on DATE NOT NULL, payment_id UUID NOT NULL, PRIMARY KEY (user_id, starts_on));
CREATE TABLE points_posting (id BIGSERIAL PRIMARY KEY, entry_id UUID NOT NULL, account TEXT NOT NULL,   -- USER:{id}, PLATFORM_ISSUED, PLATFORM_REDEEMED, EXPIRED
  points BIGINT NOT NULL, expires_on DATE, created_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE tier (code TEXT PRIMARY KEY, min_spend_paise BIGINT NOT NULL, benefits JSONB NOT NULL);
CREATE TABLE scratch_card (id UUID PRIMARY KEY, user_id UUID NOT NULL, campaign_id UUID NOT NULL, order_id UUID UNIQUE NOT NULL,
  reward JSONB, status TEXT NOT NULL, expires_at TIMESTAMPTZ NOT NULL);
```

## API

| Method & path | Caller | Purpose |
|---|---|---|
| `GET /api/v1/loyalty/me` | apps | Membership, points balance, tier, cards |
| `POST /api/v1/memberships` | apps | Buy a membership (creates a payment) |
| `POST /internal/loyalty/benefits` | pricing | Benefits for a user (free delivery, member discount, tier perks) |
| `POST /internal/points/redemptions` · commit · release | checkout | Redeem points like a coupon |
| `POST /api/v1/scratch-cards/{id}/scratch` | apps | Reveal a reward |

## Events

| Direction | Event | Why |
|---|---|---|
| Publishes | `loyalty.tier.changed` | Notification congratulates the customer |
| Consumes | `delivery.task.delivered` | Earn points, issue scratch cards, update spend for tiers |
| Consumes | `returns.return.approved` | Take back points earned on returned items |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### Membership
- Plans and purchase through payment; benefits endpoint read by pricing during quotes.

**Features:** CUS-143

<div class="gp-done" markdown>**Done when:** a member's quote shows free delivery and member prices, and a non-member's doesn't.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Points ledger
- Double-entry points postings (same rules as the money ledger); earn on delivery, reverse on return, expire after 12 months.
- Redeem in checkout with reserve → commit → release.

**Features:** CUS-144

<div class="gp-done" markdown>**Done when:** points issued − redeemed − expired = sum of user balances, checked nightly.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Tiers & badges
- Nightly tier evaluation from 6-month delivered spend; benefits per tier; `loyalty.tier.changed`.

**Features:** CUS-145

<div class="gp-done" markdown>**Done when:** a customer crossing the Silver threshold is upgraded by the next morning and notified once.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Scratch cards
- Campaigns with a budget and a reward table; the reward is decided when the card is issued (server-side), not when scratched.
- Cash rewards post to the wallet ledger; coupon rewards create a single-use coupon in promotion.

**Features:** CUS-146

<div class="gp-done" markdown>**Done when:** 10,000 simulated cards never exceed the campaign budget.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Screens & release
- Flutter: membership page, points and tier card, scratch-card animation; admin plan and campaign screens.
- Release behind the `loyalty` flag.

<div class="gp-done" markdown>**Done when:** a staging customer buys membership, earns points, and scratches a card, end to end.</div>
</div>

## Key code

```java title="domain/ScratchCardIssuer.java"
// Decide the reward at issue time, inside the budget, so scratching can't be gamed.
Reward pick(Campaign c, RandomGenerator rng) {
    if (c.remainingBudgetPaise() <= 0) return Reward.betterLuckNextTime();
    var r = c.rewardTable().draw(rng);                        // weighted by configured odds
    return r.costPaise() <= c.remainingBudgetPaise() ? r : Reward.betterLuckNextTime();
}
```

## Jira

Epic `SVC-loyalty` · one story per feature · stories `SVC-loyalty-T1` … `T5` with sub-tasks. Labels: `growth`,
`svc-loyalty`, `week-36`, `sprint-18`.
