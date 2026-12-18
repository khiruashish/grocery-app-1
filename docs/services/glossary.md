# Glossary

<div class="gp-banner" markdown>
The technical and back-office terms used in the **All 26 Services** guides, in plain words, each with the
guide where it matters most. Business basics (SKU, MRP, GST, dark store, buy box…) are in the
[How It Works glossary](../how-it-works/glossary.md); build basics (saga, outbox, idempotency key) are
also in the [Reference glossary](../reference/glossary.md).
</div>

[A](#a) · [B](#b) · [C](#c) · [D](#d) · [E](#e) · [F](#f) · [G](#g) · [I](#i) · [J](#j) · [K](#k) ·
[L](#l) · [M](#m) · [N](#n) · [O](#o) · [P](#p) · [Q](#q) · [R](#r) · [S](#s) · [T](#t) · [V](#v) ·
[W](#w)

## A

A/B test (experiment)
:   Showing two versions of something to two random groups of users and measuring which does better. Each
    user must always land in the same group. [analytics](analytics.md#key-code), [recommendation](recommendation.md)

Acceptance criteria
:   The conditions that make a feature "done", written as **Given** (the situation) / **When** (the action) /
    **Then** (the result). Every feature row in the guides has one, and it becomes the Jira story's
    description. [Jira backlog](jira.md)

Allocation (of a discount)
:   Splitting one discount across the order's lines in proportion to their value, with the last line taking
    the rounding remainder. Refunds and GST depend on it. [promotion](promotion.md#key-code)

Append-only
:   A table whose rows are only ever added, never updated or deleted. Corrections are new rows. Ledger
    postings work this way. [wallet-ledger](wallet-ledger.md)

Audit log
:   A record of who changed what, when, with the before and after values. Required for promotions, seller
    approvals, and anything touching money. [promotion](promotion.md), [seller](seller.md)

## B

Backfill
:   A one-off job that loads existing data into a new store, such as filling a new search index from catalog,
    pricing, and inventory before switching traffic to it. [search](search.md)

BFF (backend-for-frontend)
:   An API layer for one kind of app (web, mobile, admin) that combines several service calls into one
    screen-shaped response. It owns no data. [BFFs](bff.md)

BNPL (buy now, pay later)
:   A payment method where a provider pays the platform in full and the customer pays the provider later.
    [wallet-ledger](wallet-ledger.md)

Bucketing
:   Turning a user id into a number from 0 to 99 with a hash, so the same user always gets the same
    feature-flag or experiment result. [analytics](analytics.md#key-code), [Platform & login](theme-platform.md)

Build-step story
:   A Jira story for one build step of a guide (`SVC-promotion-T3`), with its tasks as sub-tasks.
    [Jira backlog](jira.md#how-it-is-structured)

Buy-box score
:   The number used to decide which seller's offer gets the "Add to cart" button: a weighted mix of price,
    delivery speed, and seller rating. [seller](seller.md#key-code)

## C

Chart of accounts
:   The fixed list of ledger accounts (platform cash, gateway clearing, gift-card liability, customer
    wallets, rider earnings…) that every posting goes to. [wallet-ledger](wallet-ledger.md)

Circuit breaker
:   A switch that stops calling a failing or slow service for a while, so one bad service doesn't slow down
    everything. BFFs use it to return the rest of a screen. [BFFs](bff.md)

Claim (vs return)
:   A **claim** is refunded without collecting the item (a squashed banana); a **return** needs a pickup
    and a quality check first (a parcel). [returns](returns.md)

ClickHouse
:   A fast database for analytics over billions of events. Analytics never queries the services' own
    databases. [analytics](analytics.md)

Co-purchase (and lift)
:   How often two items are bought in the same order. **Lift** compares that to chance, so items everyone
    buys (milk) don't appear next to everything. [recommendation](recommendation.md#key-code)

Commission plan
:   The percentage a marketplace keeps from each sale, set per category and attached to each seller.
    [seller](seller.md), [settlement](settlement.md)

Compensation
:   The "undo" for a saga step when a later step fails: release stock, release a coupon, refund a payment.
    New services add steps (RESERVE_PROMOTION, WALLET_HOLD) with their own compensations.
    [promotion](promotion.md), [wallet-ledger](wallet-ledger.md)

Confidence interval
:   The range an A/B test result probably lies in. If the interval for "variant minus control" doesn't
    include zero, the difference is probably real. [analytics](analytics.md)

Contract test
:   A test that checks two services agree on an API or event format, such as pricing's call to promotion's
    evaluate endpoint. [promotion](promotion.md)

Credit note
:   A document that reverses all or part of an invoice, issued when an item is returned. It refers to the
    original invoice. [settlement](settlement.md)

Credit terms
:   Letting an approved business order now and pay within a set number of days, up to a credit limit.
    [B2B & ads](theme-b2b-ads.md)

Cycle count
:   Counting a few bins every day so every location is checked regularly without closing the store.
    Differences become stock adjustments. [fulfillment](fulfillment.md)

## D

Deduplication
:   Making sure an event processed twice has the same effect as once, by storing its `eventId` or using
    a table that drops repeats. [analytics](analytics.md), [wallet-ledger](wallet-ledger.md)

Deep link
:   A link that opens a specific screen in the app, such as a campaign push that opens the offer page.
    [CMS & campaigns](theme-cms-campaigns.md)

Device fingerprint
:   A set of signals that identify a phone, used to stop one person from creating many accounts to reuse
    new-user coupons. [Localisation & fraud](theme-localisation-fraud.md)

Double-entry
:   Recording every money movement as two or more postings that add up to zero: one account goes up,
    another goes down. Balances are always the sum of postings. [wallet-ledger](wallet-ledger.md#key-code)

DR (disaster recovery), RTO and RPO
:   Being able to run from a second region if the first is lost. **RTO** is how long recovery may take;
    **RPO** is how much recent data may be lost. [Multi-city scale-out](theme-multi-city.md)

## E

Embedding (vector)
:   A list of numbers that describes an image or text, so similar things have similar numbers. Image search
    finds packs whose embeddings are closest to the photo's. [search](search.md)

Epic
:   The top-level Jira issue for one guide (`SVC-seller`, `TH-engagement`). Feature stories and build-step
    stories sit under it. [Jira backlog](jira.md)

ETag
:   A short fingerprint of a response. The app sends it back, and if nothing changed the server answers "not
    modified" without resending the data. [BFFs](bff.md)

Evaluation set
:   A fixed list of example requests with expected outcomes, run on every prompt or model change to catch
    regressions in the AI assistant. [assistant](assistant.md)

Exposure
:   The moment a user actually sees an experiment's variant. Results count only exposed users.
    [analytics](analytics.md)

## F

Feature flag
:   A switch, stored outside the code, that turns a feature on for some or all users without a deploy.
    Every growth feature ships behind one. [Platform & login](theme-platform.md)

Feature story
:   A Jira story for one catalog feature (`SVC-promotion-CUS-078`), with its acceptance criteria and the
    step that builds it. [Jira backlog](jira.md#how-it-is-structured)

FEFO (first expiry, first out)
:   Picking the lot that expires first, while still meeting the minimum shelf life on delivery.
    [fulfillment](fulfillment.md#key-code)

Fill rate
:   Lines delivered ÷ lines ordered. A low fill rate means customers often don't get everything they
    ordered. [analytics](analytics.md), [seller](seller.md)

Flyway migration
:   A numbered SQL file (`V1__init.sql`, `V7__…`) that changes a database schema. Applied migrations are
    never edited; growth themes add new ones. [Platform & login](theme-platform.md)

## G

Growth theme
:   A week of work that adds Later features to existing services instead of building a new one (for
    example, Engagement). Its epic id starts with `TH-`. [All 26 Services](index.md#build-order-after-launch)

GSTIN verification
:   Checking a seller's or business's GST registration number against government records before trusting
    it. [seller](seller.md), [B2B & ads](theme-b2b-ads.md)

GSTR-1 / GSTR-8
:   Monthly GST returns. **GSTR-1** lists outward sales; **GSTR-8** is filed by the marketplace for the TCS
    it collected from sellers. [settlement](settlement.md)

## I

Idempotent
:   Safe to repeat: doing it twice has the same effect as once. Redemptions, refunds, journal entries, and
    the subscription run are all idempotent by a key. [returns](returns.md), [subscription](subscription.md)

Input tax credit
:   GST a business has paid on its purchases, which it can subtract from the GST it owes. Business invoices
    need the buyer's GSTIN for this. [B2B & ads](theme-b2b-ads.md)

## J

Journal entry and posting
:   A **journal entry** is one money movement (a refund, a cashback); its **postings** are the per-account
    lines, which must sum to zero. [wallet-ledger](wallet-ledger.md#data-model)

## K

k-NN search
:   "k nearest neighbours": finding the k items whose vectors are closest to a query vector. Used for image
    search. [search](search.md)

KYC (know your customer)
:   Verifying a seller's or rider's identity and documents (PAN, GSTIN, bank account, licence) before they
    can work on the platform. [seller](seller.md), [Riders at scale](theme-riders.md)

## L

Ledger
:   The append-only record of every money movement. Wallets, payouts, and tax reports are all read from it,
    so they always agree. [wallet-ledger](wallet-ledger.md), [settlement](settlement.md#key-code)

Lot (batch)
:   A quantity of one SKU received together, with the same batch number and expiry date, in one bin.
    [fulfillment](fulfillment.md#data-model)

## M

Magic link
:   A one-time login link sent by email, valid for a short time. [Platform & login](theme-platform.md)

Maintenance mode
:   A switch that makes the gateway answer customer requests with "back soon" (503) while admin and health
    checks still work. [Platform & login](theme-platform.md)

Masked calling
:   Connecting the customer and rider through a temporary virtual number, so neither sees the other's real
    number. [support](support.md)

Moderation
:   Holding user-written content (reviews, answers) for checking when automatic rules flag it.
    [review-rating](review-rating.md)

## N

`NEW-…` ids
:   Proposed features that aren't in the functionality catalog yet (assistant, BFFs, multi-city). Add them to
    the catalog if you adopt them. [assistant](assistant.md), [BFFs](bff.md)

## O

Offer
:   One seller's price and stock for a catalog SKU. One SKU can have many offers. [seller](seller.md)

Offers zone
:   The app section listing today's live deals at the customer's store. [promotion](promotion.md)

## P

Partitioning
:   Splitting a very large table into smaller pieces (by month or city) that the database manages as one.
    [Multi-city scale-out](theme-multi-city.md)

Payout cycle
:   The schedule (for example weekly) on which sellers and riders are paid for orders whose return window has
    closed. [settlement](settlement.md), [Riders at scale](theme-riders.md)

Penny drop
:   Verifying a bank account by sending ₹1 to it and checking the account holder's name returned by the bank.
    [seller](seller.md)

Pick task
:   The list of lines a picker collects for one order, sorted by bin walk order and FEFO lot.
    [fulfillment](fulfillment.md)

Pre-signed URL
:   A short-lived link that lets the app upload a file (a review photo, a document) straight to S3 without
    passing through the service. [returns](returns.md), [review-rating](review-rating.md)

Proposal (assistant)
:   The cart the AI assistant suggests. The server checks every item came from search, and nothing is added
    until the customer confirms. [assistant](assistant.md#key-code)

Putaway
:   Placing received stock into its bin and recording where it went. [fulfillment](fulfillment.md)

## Q

Quiet hours
:   Times when promotional messages aren't sent (for example 9 pm–9 am). Order updates still go out.
    [CMS & campaigns](theme-cms-campaigns.md)

## R

Read model
:   A table built from events purely for reading, such as a seller's dashboard. It can be rebuilt from the
    events at any time. [seller](seller.md)

Read replica
:   A read-only copy of a database that takes browse traffic off the main one. [Multi-city scale-out](theme-multi-city.md)

Reconciliation
:   Matching two records of the same money (the gateway's file and the ledger, or a rider's expected and
    deposited cash) and listing every difference as an exception. [settlement](settlement.md)

Redemption (reserve → commit → release)
:   Using a coupon or points in three steps, like stock: **reserve** at checkout, **commit** when the order is
    created, **release** if checkout fails or the order is cancelled. [promotion](promotion.md), [loyalty](loyalty.md)

Remote config
:   Settings the apps fetch at start-up (minimum app version, maintenance message) so they can change
    without a release. [Platform & login](theme-platform.md)

Return window
:   The days after delivery during which an item can be returned. Seller payouts wait until it closes.
    [returns](returns.md), [settlement](settlement.md)

Rollout percentage
:   The share of users who get a flagged feature (10%, then 50%, then 100%). [Platform & login](theme-platform.md)

## S

Segment
:   A saved group of customers defined by a query (for example, "bought milk in the last 30 days in
    Bengaluru"), used for campaigns. [CMS & campaigns](theme-cms-campaigns.md)

`service-template`
:   The copy-me starting point for every new service (build, layers, outbox, tests, CI), built in the
    Foundations phase. Each guide's step 1 starts from it. [MVP services](mvp-services.md)

Shadow mode
:   Running a new rule without acting on it (flag only, don't block) to measure false alarms first.
    [Localisation & fraud](theme-localisation-fraud.md)

SLA (service level agreement)
:   A time limit for something: a ticket answered within 4 hours, a seller accepting a shipment within 2.
    [support](support.md), [seller](seller.md)

Split shipment
:   One order delivered as several shipments, one per seller or warehouse, each with its own status.
    [seller](seller.md)

Sprint label
:   `sprint-NN` on every Jira issue. After launch, two growth weeks make one sprint: Weeks 21–22 are sprint 11,
    Weeks 23–24 are sprint 12, and so on. [Jira backlog](jira.md)

Structured concurrency
:   A Java way to run several calls in parallel as one unit, so they finish, fail, or cancel together. BFFs
    use it to call services at the same time. [BFFs](bff.md#key-code)

Substitution
:   Offering a similar in-stock item when the ordered one is missing. The customer approves; with no answer
    in time, the line is refunded. [fulfillment](fulfillment.md), [recommendation](recommendation.md)

Surge mode
:   A store setting for peak times or bad weather: longer delivery estimates, a surge fee, or pausing
    instant delivery. [fulfillment](fulfillment.md)

## T

TCS and TDS
:   Taxes the marketplace withholds from seller payouts: **TCS** under GST (0.5% of net taxable value since
    July 2024) and **TDS** under section 194-O (0.1% since October 2024). Keep rates in configuration.
    [settlement](settlement.md#key-code)

Tier
:   A loyalty level (Silver, Gold…) earned by spend over a period, with its own benefits. [loyalty](loyalty.md)

Tokenisation
:   Replacing a saved card with a token from the gateway, so the platform never stores the card number.
    [wallet-ledger](wallet-ledger.md)

Tool call
:   When the AI model asks the server to run a function (search, read orders, propose a cart) and gets the
    result back. Every tool call is logged and checked. [assistant](assistant.md)

Trial balance
:   The sum of all postings in the ledger. In double-entry it must always be exactly zero; the nightly check
    alerts if it isn't. [wallet-ledger](wallet-ledger.md)

## V

Verified buyer
:   A customer who actually received the product. Only verified buyers can review it. [review-rating](review-rating.md#key-code)

## W

Walk order
:   The order in which a picker passes the bins in a store. Pick lists are sorted by it so the picker walks
    one loop. [fulfillment](fulfillment.md)

Waitlist
:   Customers outside every delivery zone who asked to be told when you arrive; they're notified when a new
    zone covers their location. [Engagement](theme-engagement.md)

WhatsApp templates
:   Pre-approved message formats required by WhatsApp for business-initiated messages such as order updates.
    [CMS & campaigns](theme-cms-campaigns.md)

Widget (CMS)
:   A typed block on the home screen (banner, product rail, grid) defined as data, so marketing can change
    the layout without an app release. [CMS & campaigns](theme-cms-campaigns.md)
