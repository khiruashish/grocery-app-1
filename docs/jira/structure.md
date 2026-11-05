# Jira Structure & Workflow

<div class="gp-banner" markdown>
A simple, solo-friendly setup that still scales to a team of 5–10: **Scrum, 2-week sprints, 4 columns, labels
for everything, and GitHub automation.**
</div>

## Sprints ↔ days

| Sprint | Days | Phase(s) | Sprint goal |
|---|---|---|---|
| 1 | 1–10 | Discovery + System design | Scope and design written down |
| 2 | 11–20 | Database & API + Foundations (part 1) | Design frozen; local stack and shared libs |
| 3 | 21–30 | Foundations (part 2) + identity + catalog | Template service in CI; login works |
| 4 | 31–40 | catalog, serviceability, pricing, inventory | Store-specific catalog with prices |
| 5 | 41–50 | inventory, cart, payment, order | Cart works; payments in sandbox |
| 6 | 51–60 | order + checkout saga | 💳 First paid order |
| 7 | 61–70 | delivery, notification, search | 🛵 First delivered order |
| 8 | 71–80 | Angular web + admin console | 🌐 Web app usable |
| 9 | 81–90 | Flutter customer + rider apps | Both apps feature-complete |
| 10 | 91–100 | Mobile release + launch | 🚀 Launch |
| 11+ | Weeks 21–44 | Growth (2 weeks per sprint) | One growth theme per sprint |

Filter a sprint's stories with **`project = GRO AND labels = sprint-03`**, select all, and use **Bulk change →
Move to sprint**.

## Labels

| Label | Meaning | Example JQL |
|---|---|---|
| `mvp` / `growth` | Before / after launch | `labels = mvp AND status != Done` |
| `phase-NN` | Plan phase | `labels = phase-06` |
| `sprint-NN` | Planned sprint | `labels = sprint-05` |
| `day-NNN` | Plan day | `labels = day-047` |
| `week-NN` | Growth week | `labels = week-22` |
| `cus-002`, `rid-009`, … | Feature IDs from the catalog | `labels in (cus-090, cus-091)` |
| `svc-<service>` | Owning service (growth stories) | `labels = svc-promotion` |
| `beta`, `bug`, `tech-debt` | Add these yourself | `labels = beta AND priority = High` |

!!! tip "Useful saved filters"
    - **Today:** `project = GRO AND labels = day-0NN`
    - **MVP left:** `project = GRO AND labels = mvp AND issuetype = Story AND status != Done ORDER BY key`
    - **Feature status:** `project = GRO AND labels = cus-090`

## Workflow

```mermaid
stateDiagram-v2
  [*] --> ToDo
  ToDo --> InProgress: start work (branch created)
  InProgress --> InReview: PR opened
  InReview --> InProgress: changes requested
  InReview --> Done: PR merged + Done-when true
  Done --> [*]
```

**Definition of Done** for a story: the "Done when" line is true, tests are green in CI, the PR is merged, and the
[new-service checklist](../toolkit/new-service-checklist.md) is ticked where it applies.

## Issue types you'll add along the way

| Type | When | Example |
|---|---|---|
| **Bug** | Something that worked is broken | `Cart total wrong when qty = max` |
| **Task** | Work that isn't a feature | `Upgrade Spring Boot to 4.x.y` |
| **Spike** (a Task labelled `spike`) | Time-boxed research | `Spike: Keycloak SMS OTP authenticator (4h)` |
| **Story** | New features from customer feedback | `CUS-163 · Schedule a recurring order` (add it to the catalog too) |

## Estimation

Each day-story is about **1 day ≈ 3 story points**. Don't estimate the sub-tasks. After Sprint 1, compare done vs
planned points: if you finished 7 of 10 days, plan 7 days for Sprint 2 and move the rest. That's normal.

## GitHub ↔ Jira automation

1. Install **GitHub for Jira** and connect the repo. Branches, commits, and PRs that mention `GRO-123` show up on the issue.
2. Project settings → **Automation** → add these rules:

| Trigger | Action |
|---|---|
| Branch created (with issue key) | Transition issue → **In Progress** |
| Pull request created | Transition issue → **In Review** |
| Pull request merged | Transition issue → **Done** + comment "Merged in PR #…" |
| All sub-tasks done | Transition the parent story → **In Review** |

3. **Smart commits** (optional): `git commit -m "GRO-123 #comment reserve stock with row locks #time 2h"`.

```bash title="branch naming"
git switch -c feature/GRO-123-reserve-stock
```

```bash title="commit message"
git commit -m "GRO-123 feat(inventory): reserve stock with row locks"
```
