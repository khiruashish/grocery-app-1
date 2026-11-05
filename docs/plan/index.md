# Day-by-Day Plan

<div class="gp-banner" markdown>
**100 working days to launch**, in 10 phases, plus a growth phase after launch. One day is about **6–8
focused hours** for one developer. Each day has tasks and a **Done when** line. Don't move on until
that line is true.
</div>

<div class="gp-timeline">
<a href="phase-01-discovery/"><b>Days 1–5</b>Discovery</a>
<a href="phase-02-system-design/"><b>Days 6–10</b>System design</a>
<a href="phase-03-database-api/"><b>Days 11–15</b>Database & API</a>
<a href="phase-04-foundations/"><b>Days 16–25</b>Foundations</a>
<a href="phase-05-core-services/"><b>Days 26–45</b>Core services</a>
<a href="phase-06-checkout-orders/"><b>Days 46–60</b>Checkout & orders</a>
<a href="phase-07-delivery-search/"><b>Days 61–70</b>Delivery & search</a>
<a href="phase-08-angular-web/"><b>Days 71–80</b>Angular web</a>
<a href="phase-09-flutter-mobile/"><b>Days 81–92</b>Flutter mobile</a>
<a href="phase-10-launch/"><b>Days 93–100</b>Launch</a>
</div>

!!! tip "Plan + Solution + Jira"
    Each day here has a matching **how-to** in the [Solution](../solution/index.md) tab (same day number) and a
    matching **story** in the [Jira backlog](../jira/index.md) (`labels = day-0NN`).

## Milestones

| Day | Milestone | Proves that… |
|---|---|---|
| 5 | 📋 **Scope frozen** | You know exactly what the MVP does and doesn't do |
| 15 | 📐 **Design frozen** | Services, tables, APIs, and events are written down and reviewed |
| 25 | 🧱 **Foundations ready** | A template service builds, tests, runs locally, and passes CI |
| 45 | 🛒 **Browse & cart work** | A logged-in user can find products and fill a cart |
| 60 | 💳 **First paid order** | The checkout saga works end to end, including failures |
| 70 | 🛵 **First delivered order** | Rider assignment, tracking, and notifications work |
| 80 | 🌐 **Web app usable** | A customer can shop on the Angular site |
| 92 | 📱 **Mobile apps in test tracks** | Android (Play internal testing) and iOS (TestFlight) |
| 100 | 🚀 **Launch** | Real customers in one city / a few pincodes |

## Daily rhythm

| Time | Activity |
|---|---|
| 15 min | Read today's plan, write the [daily log](../toolkit/daily-log.md) goals |
| 3 h | Deep work block 1: the hardest task first |
| 3 h | Deep work block 2: finish, write tests |
| 30 min | Commit, push, open a PR, update the backlog |
| 15 min | Log what's done, what's blocked, and tomorrow's first task |

!!! tip "Every 5th day is a review day"
    Days 5, 10, 15, 20… end with a short review. Demo what works, update the plan, and fix anything
    that slipped. If you fall behind, **cut scope, not tests**.

## Working as a team

With 3–5 people, run Phases 1–4 **together**. After that, split into lanes:

| Lane | Phases |
|---|---|
| Backend A | 5 (identity, catalog, serviceability, pricing) → 7 (search) |
| Backend B | 5 (inventory, cart) → 6 (payment, order, checkout) → 7 (delivery, notification) |
| Web | 8, starting on Day 26 against the OpenAPI mocks |
| Mobile | 9, starting on Day 26 against the OpenAPI mocks |
| Everyone | 10 (launch) |
