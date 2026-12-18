# Week 23 · wallet-ledger-service

<div class="gp-banner" markdown>
**One place where every rupee is written down.** The ledger records all money movements with
**double-entry** bookkeeping, and the customer wallet, cashback, gift cards, split payments, and rider
tips are built on top of it. Get this right and refunds, payouts, and audits all reconcile.
</div>

| | |
|---|---|
| **Type** | New domain service |
| **Service** | `wallet-ledger-service` |
| **Build** | Week 23 |
| **Owns** | accounts, journal entries, postings, wallets, gift cards |
| **Database** | PostgreSQL `ledger` (append-only postings) |
| **Depends on** | payment (top-ups, split pay), order (cashback, tips), returns (refund to wallet) |
| **Jira epic** | `SVC-wallet-ledger` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| FIN-008 | Double-entry ledger for all money movements | Given any money movement, when it is recorded, then it is one journal entry whose postings sum to zero, and no balance is ever updated without a posting |
| CUS-096 | App wallet balance and cashback | Given a delivered order with 5% cashback, when the order is delivered, then the wallet shows the cashback with its source, and the balance equals the sum of the wallet's postings |
| CUS-097 | Gift cards | Given a ₹500 gift card code, when a customer redeems it, then ₹500 moves from the gift-card liability account to their wallet, and the code can't be redeemed again |
| CUS-099 | Split payment (wallet + UPI) | Given a ₹451 order and ₹100 in the wallet, when the customer chooses split pay, then ₹100 is held from the wallet and a ₹351 UPI intent is created; if UPI fails, the ₹100 hold is released |
| CUS-095 | Saved, tokenised payment methods | Given a card paid once with consent, when the customer pays again, then the card appears as a gateway token (last 4 digits only), and the platform stores no card number |
| CUS-098 | Pay later / BNPL (Simpl, LazyPay) | Given an eligible customer, when they pick a BNPL provider at checkout, then the provider's eligibility check and payment flow complete and the order is paid in full to the platform |
| CUS-084 | Tip the rider | Given a delivered order, when the customer adds a ₹20 tip, then it is charged, posted to the rider's earnings account, and shown on the rider's earnings screen |

## Data model

```sql title="ledger: V1__init.sql"
CREATE TABLE account (
  id UUID PRIMARY KEY, owner_type TEXT NOT NULL,   -- CUSTOMER, RIDER, SELLER, PLATFORM
  owner_id UUID, kind TEXT NOT NULL,               -- WALLET, CASHBACK, GIFT_CARD_LIABILITY, GATEWAY_CLEARING, RIDER_EARNINGS, ...
  currency CHAR(3) NOT NULL DEFAULT 'INR', UNIQUE (owner_type, owner_id, kind));
CREATE TABLE journal_entry (
  id UUID PRIMARY KEY, kind TEXT NOT NULL,         -- TOPUP, CASHBACK, REFUND, SPLIT_HOLD, TIP, GIFT_CARD_REDEEM ...
  idempotency_key TEXT UNIQUE NOT NULL, ref_type TEXT, ref_id UUID,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE posting (
  id BIGSERIAL PRIMARY KEY, entry_id UUID NOT NULL REFERENCES journal_entry(id),
  account_id UUID NOT NULL REFERENCES account(id), amount_paise BIGINT NOT NULL CHECK (amount_paise <> 0));
CREATE TABLE gift_card (code_hash TEXT PRIMARY KEY, amount_paise BIGINT NOT NULL, status TEXT NOT NULL,
  redeemed_by UUID, expires_at TIMESTAMPTZ NOT NULL);
-- Postings are never updated or deleted: corrections are new entries.
REVOKE UPDATE, DELETE ON posting FROM PUBLIC;
```

## API

| Method & path | Caller | Purpose |
|---|---|---|
| `POST /internal/entries` | payment, order, returns, settlement | Post a balanced journal entry (idempotent by key) |
| `GET /api/v1/wallet` · `/wallet/transactions` | apps | Balance and statement |
| `POST /api/v1/gift-cards/redeem` | apps | Redeem a code into the wallet |
| `POST /internal/wallet/holds` · `/{id}/capture` · `/{id}/release` | checkout | Hold wallet money during split pay |
| `POST /api/v1/orders/{id}/tip` | apps | Tip the rider after delivery |

## Events

| Direction | Event | Why |
|---|---|---|
| Publishes | `ledger.entry.posted` | Settlement and analytics read money movements |
| Consumes | `delivery.task.delivered` | Credit cashback once the order is delivered |
| Consumes | `payment.payment.succeeded` | Record gateway money arriving (clearing account) |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### The double-entry core
- Migration above; chart of accounts seeded (platform cash, gateway clearing, gift-card liability, cashback expense).
- `post(entry)`: reject unless postings sum to zero; idempotent by key; balances derived with `SUM(amount_paise)`.
- Property-based tests: random sequences of entries always keep the trial balance at zero.

**Features:** FIN-008

<div class="gp-done" markdown>**Done when:** the trial balance across all accounts is exactly 0 after 10,000 random entries.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Wallet, cashback & gift cards
- Wallet account per customer, created on first use; statement API with paging.
- Cashback rule consumes `delivery.task.delivered`; gift cards stored as a hash of the code, redeemed once.

**Features:** CUS-096, CUS-097

<div class="gp-done" markdown>**Done when:** a delivered order credits cashback once even if the event arrives twice, and a gift card redeems exactly once under concurrency.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Split payment
- Hold → capture → release on the wallet, mirroring stock reservations.
- Checkout gets an optional WALLET_HOLD step before CREATE_PAYMENT; compensation releases the hold.

**Features:** CUS-099

<div class="gp-done" markdown>**Done when:** a failed UPI payment in a split checkout leaves the wallet balance unchanged.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Saved methods, BNPL & tips
- Gateway tokenisation for cards (store the token and last 4 digits only), with explicit consent.
- BNPL providers as extra payment methods behind the `PaymentGateway` port.
- Tip endpoint: charge, then post to the rider's earnings account.

**Features:** CUS-095, CUS-098, CUS-084

<div class="gp-done" markdown>**Done when:** a sandbox BNPL payment completes, and a ₹20 tip appears on the rider's earnings statement.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Screens, reconciliation & release
- Flutter wallet screen, gift-card redeem, split-pay toggle, tip sheet; admin ledger viewer.
- Nightly job: trial balance = 0 and wallet balances = sum of postings; alert on any difference.
- Staging E2E; release behind the `wallet` flag to 10%.

<div class="gp-done" markdown>**Done when:** the nightly reconciliation runs green on staging for 3 nights in a row.</div>
</div>

## Key code

```java title="domain/JournalEntry.java"
public record JournalEntry(UUID id, String kind, String idempotencyKey, List<Posting> postings) {
    public JournalEntry {
        if (postings.size() < 2) throw new DomainException("entry-too-small", 422, "An entry needs at least two postings");
        long sum = postings.stream().mapToLong(Posting::amountPaise).sum();
        if (sum != 0) throw new DomainException("unbalanced-entry", 422, "Postings must sum to zero, got " + sum);
    }
}
// Cashback of ₹22.55 on a delivered order:
//   CASHBACK_EXPENSE (platform)  +2255
//   WALLET (customer)            -2255   (liability: money we owe the customer)
```

!!! danger "Never `UPDATE balance`"
    A balance column that's updated in place can't be audited. Balances are always the sum of postings;
    cache them if you need speed, and rebuild the cache from postings.

## Jira

Epic `SVC-wallet-ledger` · one story per feature · stories `SVC-wallet-ledger-T1` … `T5` with sub-tasks.
Labels: `growth`, `svc-wallet-ledger`, `week-23`, `sprint-12`.
