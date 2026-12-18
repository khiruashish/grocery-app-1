# Week 32 · Riders at scale

<div class="gp-banner" markdown>
**Riders are the biggest cost and the hardest people to keep.** This week adds proper onboarding with
document checks, shift booking, an earnings dashboard with incentives, bank payouts, and an SOS button.
Delivery-service gets the onboarding and safety features; settlement-service gets the money.
</div>

| | |
|---|---|
| **Type** | Growth theme (extends MVP and new services) |
| **Service** | `delivery-service`, `settlement-service` |
| **Build** | Week 32 |
| **Owns** | nothing new; adds rider documents, shifts, earnings, and payouts |
| **Database** | delivery and settlement databases (new migrations only) |
| **Depends on** | wallet-ledger (rider earnings accounts), a background-check provider, a payouts API |
| **Jira epic** | `TH-riders` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| RID-001 | Rider onboarding: documents (DL, RC, Aadhaar), background check | Given a new rider, when they upload their driving licence, vehicle RC, and ID, then each is verified (API or manual), a background check runs, and they can't take tasks until all pass |
| RID-003 | Book shifts | Given published shifts per store with caps, when a rider books one, then they're guaranteed tasks priority in that shift, and a full shift can't be booked |
| RID-012 | Earnings dashboard | Given a rider's delivered tasks, when they open earnings, then today's and this week's earnings are shown per task (base + distance + surge + incentive + tips) |
| RID-013 | Incentives and surge pay | Given an incentive "20 deliveries on Saturday = ₹300", when a rider completes the 20th, then ₹300 is added to their earnings once |
| RID-014 | Payout to bank account | Given a rider's weekly earnings, when the payout runs, then the net amount is transferred to their verified bank account and the reference is shown in the app |
| FIN-006 | Rider payouts | Given all riders' earnings for the week, when finance runs the payout, then every payout ties out to the ledger, and failed transfers are retried and reported |
| RID-015 | SOS / emergency button | Given a rider in trouble, when they press and hold SOS, then their live location goes to the safety team and an emergency contact within seconds, and the active order is reassigned |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### Onboarding & documents
- delivery: `rider_document` table (new migration); uploads to S3; verification through a provider or the ops console; background check status.
- A rider is `ACTIVE` only when every check passes.

**Features:** RID-001

<div class="gp-done" markdown>**Done when:** a rider with an unverified licence can't go online.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Shifts
- `shift` and `shift_booking` tables with caps per store; assignment gives booked riders priority.

**Features:** RID-003

<div class="gp-done" markdown>**Done when:** two riders racing for the last slot in a shift result in one booking.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Earnings & incentives
- settlement: earnings per task from `delivery.task.delivered` (base + distance + surge + incentive), posted to the rider's ledger account; tips from Week 23 included.
- Incentive rules evaluated on each delivery, paid once.

**Features:** RID-012, RID-013

<div class="gp-done" markdown>**Done when:** the 20th Saturday delivery adds the ₹300 incentive once, and the earnings screen equals the ledger.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Weekly payouts
- Payout cycle for riders (minus COD cash still held, from the COD reconciliation); bank transfer through the payouts API.

**Features:** RID-014, FIN-006

<div class="gp-done" markdown>**Done when:** a dry-run week pays every rider the ledger amount, and a failed transfer is retried and reported.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### SOS & release
- Press-and-hold SOS in the rider app; alert to the safety team console and an emergency contact; reassign the active order.

**Features:** RID-015

<div class="gp-done" markdown>**Done when:** an SOS test reaches the safety console in under 5 seconds with a live location.</div>
</div>

## Jira

Epic `TH-riders` · one story per feature · stories `TH-riders-T1` … `T5` with sub-tasks. Labels: `growth`,
`svc-delivery`, `svc-settlement`, `week-32`, `sprint-16`.
