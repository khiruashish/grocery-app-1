# Jira from Day 1

<div class="gp-banner" markdown>
**Can we create Jira tasks from Day 1? Yes, and you should.** Day 1 is itself work (vision, research, repo
setup), so it belongs in Jira too. The playbook comes with a **ready-made backlog**: 33 epics, 209 stories, and
251 sub-tasks covering all 100 days and every one of the 225 catalog features.
</div>

## Why start on Day 1

| Reason | What it gives you |
|---|---|
| Planning is work too | Days 1–15 produce documents and decisions. Tracking them shows real progress before any code. |
| One source of truth | The plan, the feature IDs, and the Git commits all point at the same Jira keys |
| Velocity from the start | After Sprint 1 (Days 1–10) you know your real pace, and can re-plan early instead of in month 4 |
| Traceability | "Is CUS-090 (UPI) done?" → search `labels = cus-090` in Jira |
| Team-ready | When someone joins, the board shows what's done, what's next, and why |

## Day 1 setup (30 minutes)

- [ ] Sign up for **Jira** (the free plan covers up to 10 users) at atlassian.com.
- [ ] Create a project using the **Scrum** template. Name: `Grocery App`, key: **`GRO`**.
      Choose **company-managed** if you want components and more control; team-managed is fine for a solo builder.
- [ ] Settings → Issue types: make sure **Epic, Story, Task, Bug, Sub-task** exist.
- [ ] Board columns: **To Do → In Progress → In Review → Done** (In Review = PR open).
- [ ] Sprint length: **2 weeks = 10 working days**, so Sprint 1 = Days 1–10, Sprint 2 = Days 11–20, …
- [ ] Import the backlog: [CSV import](import.md) (5 minutes) or the [API script](import.md#option-b-create-issues-with-the-api-script).
- [ ] Install **GitHub for Jira** (Atlassian Marketplace, free) and connect your repo.
- [ ] Start Sprint 1: move the 10 "Day 1…Day 10" stories into it (filter `labels = sprint-01`).

## How the backlog is organised

```mermaid
flowchart TB
  E1[Epic: Phase 5 · Core Services] --> S1[Story: Day 40 · Reserve / confirm / release]
  S1 --> T1[Sub-task: POST /reservations locks rows…]
  S1 --> T2[Sub-task: Confirm and release…]
  E2[Epic: Week 22 · promotion-service] --> S2[Story: CUS-078 · Apply a coupon]
```

| Level | From the playbook | Count | Example |
|---|---|---|---|
| **Epic** | Each plan phase (1–10) + each growth week | 33 | `Phase 6 · Checkout & Orders (Days 46–60)` |
| **Story** | Each plan day (MVP) + each Later feature (growth) | 100 + 109 | `Day 47 · Create payment intent` |
| **Sub-task** | Each bullet of a day | 251 | `Create a Razorpay or Cashfree test account…` |

Every issue has **labels** for filtering: `mvp`/`growth`, `phase-06`, `sprint-05`, `day-047`, and the
feature IDs it delivers (`cus-090`, `cus-091`…). More on this in [Structure & workflow](structure.md).

## Your daily routine in Jira

| When | Do this |
|---|---|
| Morning | Open the board, drag today's story (`Day N · …`) to **In Progress** |
| While working | Create the branch from the Jira issue: `feature/GRO-123-reserve-stock` |
| Each commit | Put the key in the message: `GRO-123 reserve stock with row locks` |
| PR opened | The story moves to **In Review** (automation rule) |
| PR merged + "Done when" true | Move it to **Done**, and log anything unfinished as a new issue |
| Evening | Write the [daily log](../toolkit/daily-log.md); comment blockers on the issue |
