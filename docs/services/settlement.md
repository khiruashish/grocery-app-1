# Week 31 · settlement-service

<div class="gp-banner" markdown>
**Making sure everyone is paid the right amount, and proving it.** Settlement reconciles gateway reports
and COD cash, pays sellers their net amount after commission and taxes, issues invoices and credit notes,
and produces the data for tax returns. It reads money from the [ledger](wallet-ledger.md), not from
orders, so the numbers always agree.
</div>

| | |
|---|---|
| **Type** | New domain service |
| **Service** | `settlement-service` |
| **Build** | Week 31 |
| **Owns** | reconciliation runs, settlement statements, payouts, invoices and credit notes, tax report extracts |
| **Database** | PostgreSQL `settlement` + S3 (reports and PDFs) |
| **Depends on** | wallet-ledger (money movements), payment (gateway reports), seller (commission plans, bank details), order and returns (invoice lines) |
| **Jira epic** | `SVC-settlement` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| FIN-001 | Reconcile against payment-gateway settlement reports | Given yesterday's gateway settlement file, when reconciliation runs, then every payment and refund is matched to the ledger, and unmatched or mismatched items appear in an exceptions list |
| FIN-004 | COD cash reconciliation per rider and store | Given riders who collected cash, when they deposit it at the store, then each rider's expected and deposited amounts are compared and shortfalls are flagged the same day |
| FIN-005 | Seller settlements and commission | Given delivered shipments past their return window, when the payout cycle runs, then each seller's payout = sales − commission − fees − GST on fees − TCS − TDS − returns, posted to the ledger |
| SEL-011 | Settlement statements and payouts | Given a payout cycle, when it completes, then the seller sees a statement with every order line and deduction, and the bank transfer reference |
| SEL-012 | Commission and TCS/TDS reports | Given a month, when the seller downloads tax reports, then TCS and TDS deducted are listed per order, matching the amounts filed |
| SEL-013 | Invoices and credit notes | Given a delivered marketplace shipment, when it is invoiced, then a GST invoice in the seller's name (seller GSTIN) with the seller's per-financial-year number is generated; a return produces a credit note referencing it |
| FIN-007 | Tax reports: GSTR-1 data, TCS (GSTR-8), TDS | Given a month, when finance exports tax data, then GSTR-1 (outward supplies), GSTR-8 (TCS collected), and TDS data are produced and tie out to the ledger |

## Data model

```sql title="settlement: V1__init.sql"
CREATE TABLE recon_run (id UUID PRIMARY KEY, kind TEXT NOT NULL,   -- GATEWAY, COD
  business_date DATE NOT NULL, status TEXT NOT NULL, matched INT, exceptions INT, UNIQUE (kind, business_date));
CREATE TABLE recon_exception (id UUID PRIMARY KEY, run_id UUID REFERENCES recon_run(id), ref TEXT NOT NULL,
  reason TEXT NOT NULL, expected_paise BIGINT, actual_paise BIGINT, resolved_by UUID, resolved_at TIMESTAMPTZ);
CREATE TABLE payout (id UUID PRIMARY KEY, payee_type TEXT NOT NULL, payee_id UUID NOT NULL,
  cycle_start DATE NOT NULL, cycle_end DATE NOT NULL, gross_paise BIGINT NOT NULL, deductions JSONB NOT NULL,
  net_paise BIGINT NOT NULL, status TEXT NOT NULL, bank_ref TEXT, UNIQUE (payee_type, payee_id, cycle_end));
CREATE TABLE invoice (id UUID PRIMARY KEY, number TEXT UNIQUE NOT NULL, kind TEXT NOT NULL,   -- INVOICE, CREDIT_NOTE
  order_id UUID NOT NULL, seller_id UUID, fy TEXT NOT NULL, lines JSONB NOT NULL, totals JSONB NOT NULL,
  pdf_key TEXT, refers_to UUID REFERENCES invoice(id), issued_at TIMESTAMPTZ NOT NULL);
CREATE TABLE invoice_sequence (issuer TEXT NOT NULL, fy TEXT NOT NULL, next_no BIGINT NOT NULL, PRIMARY KEY (issuer, fy));
```

## API

| Method & path | Caller | Purpose |
|---|---|---|
| `POST /internal/recon/gateway?date=` | scheduler | Import the gateway file and reconcile |
| `POST /api/v1/stores/{id}/cod-deposits` | store console | Record a rider's cash deposit |
| `GET /api/v1/admin/recon/exceptions` · resolve | finance console | Work the exceptions list |
| `GET /api/v1/sellers/me/statements` · `/tax-reports?month=` | seller portal | Statements, TCS/TDS |
| `GET /api/v1/orders/{id}/invoice` | apps | Download the GST invoice |
| `GET /api/v1/admin/tax/{gstr1|gstr8|tds}?month=` | finance console | Tax extracts |

## Events

| Direction | Event | Why |
|---|---|---|
| Publishes | `settlement.payout.paid` | Seller notification; ledger records the bank transfer |
| Consumes | `ledger.entry.posted` | Build each payee's balance for the cycle |
| Consumes | `delivery.task.delivered` | Invoice the order; start the return-window clock |
| Consumes | `returns.return.approved` | Credit note; reverse the seller's share |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### Schema & invoices
- Migration above; invoice numbers per issuer (each seller) and financial year, allocated in a locked sequence row.
- Seller invoice on delivery of a marketplace shipment; credit note on return, referencing the invoice; PDF to S3.
- The MVP customer invoice from order-service (Day 52) stays as it is for the platform's own stock; this step adds invoices issued on behalf of sellers.

**Features:** SEL-013

<div class="gp-done" markdown>**Done when:** invoice numbers have no gaps or duplicates under 50 parallel deliveries, and a return produces a matching credit note.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Gateway & COD reconciliation
- Import the gateway's daily settlement file; match by gateway payment id and amount; exceptions list.
- COD: expected cash per rider from delivered COD orders vs deposits recorded at the store.

**Features:** FIN-001, FIN-004

<div class="gp-done" markdown>**Done when:** a test file with one missing and one mismatched payment produces exactly two exceptions.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Seller payouts
- Payout cycle (e.g. weekly) for shipments whose return window has closed; deductions from the commission plan and tax rules.
- Post the payout as a ledger entry, then send the bank transfer through a payouts API; store the bank reference.

**Features:** FIN-005

<div class="gp-done" markdown>**Done when:** the worked example (₹1,180 sale) pays ₹968.03, and a return after the payout is deducted from the next cycle.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Statements & tax reports
- Seller statements per cycle, line by line; monthly TCS and TDS reports per seller.
- Finance exports: GSTR-1 data, GSTR-8 (TCS), TDS, all tying out to ledger totals.

**Features:** SEL-011, SEL-012, FIN-007

<div class="gp-done" markdown>**Done when:** the month's GSTR-8 TCS total equals the sum of TCS postings in the ledger.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Screens & release
- Finance console: reconciliation runs, exceptions, payouts; seller portal statements and downloads.
- Dry-run payouts for 2 cycles with finance checking by hand before real money moves.

<div class="gp-done" markdown>**Done when:** finance signs off two dry-run cycles with no unexplained differences.</div>
</div>

## Key code

```java title="domain/SellerPayout.java"
// Rates come from configuration with effective dates (tax rates change); these are the 2024–25 values.
long commission = pct(gross, plan.rateBps(category));              // e.g. 800 bps = 8%
long fees = commission + fixedFee + shippingFee;
long gstOnFees = pct(fees, 1800);                                  // 18% GST on platform services
long tcs = pct(taxableValue, 50);                                  // 0.5% of net taxable value (GST TCS)
long tds = pct(gross, 10);                                         // 0.1% under section 194-O
long net = gross - fees - gstOnFees - tcs - tds - returnsReversed;
```

!!! note "Generate payouts from the ledger"
    The payout reads the seller's ledger postings for the cycle, not the orders table. Orders change
    (returns, adjustments); the ledger is append-only, so a payout can always be explained line by line.

## Jira

Epic `SVC-settlement` · one story per feature · stories `SVC-settlement-T1` … `T5` with sub-tasks.
Labels: `growth`, `svc-settlement`, `week-31`, `sprint-16`.
