# Jira Backlog for This Tab

<div class="gp-banner" markdown>
Every guide in this tab is a ready Jira backlog: **23 epics · 120 feature stories · 119 build-step stories
· 220 sub-tasks = 482 issues**, covering all **109 Later features** from the catalog plus 11 proposed
ones. It is generated from these pages, so the pages and the backlog always agree.
</div>

[:material-download: Download grocery-services-jira-import.csv](../assets/jira/grocery-services-jira-import.csv){ .md-button .md-button--primary }
[:material-download: Main backlog without its growth part](../assets/jira/grocery-jira-mvp-only.csv){ .md-button }

## How it is structured

```mermaid
flowchart TD
  E[Epic · SVC-promotion<br/>Week 22 · promotion-service] --> F1[Story · CUS-078 · Apply a coupon<br/>acceptance criteria]
  E --> F2[Story · ADM-013 · Coupon management]
  E --> T1[Story · promotion · Step 1 · Schema & benefit model]
  E --> T3[Story · promotion · Step 3 · Evaluate & coupons]
  T1 --> S1[Sub-task · Copy service-template…]
  T1 --> S2[Sub-task · Model benefits as a sealed interface…]
  F1 -. "built in" .-> T3
```

| Issue | Id pattern | What it holds |
|---|---|---|
| **Epic** | `SVC-<service>` or `TH-<theme>` | One guide page: goal, owner service, database, dependencies, link to the guide |
| **Feature story** | `SVC-promotion-CUS-078` | One feature: acceptance criteria (Given / When / Then) and which step builds it |
| **Build-step story** | `SVC-promotion-T3` | One step: tasks, definition of done, features delivered |
| **Sub-task** | `SVC-promotion-T3-1` | One task from the step |

Labels follow the [main backlog's scheme](../jira/structure.md#labels): `growth`, `week-NN`, `sprint-NN`,
`svc-<service>`, the feature id (e.g. `cus-078`), plus `feature` or `build-step`.

!!! tip "Useful filters"
    - **This sprint:** `project = GRO AND labels = sprint-11`
    - **One service:** `project = GRO AND labels = svc-seller`
    - **Is a feature done?** `project = GRO AND labels = cus-078 AND labels = feature`
    - **Work left this week:** `project = GRO AND labels = week-22 AND labels = build-step AND status != Done`

## Which file to import

The [main backlog](../jira/import.md) already has a simpler **growth part**: one epic per week (`EP-W21`…)
with one story per Later feature (`F-…`), without build steps or acceptance criteria. This tab's backlog
replaces that part. Don't import both, or each Later feature appears twice.

| You are… | Import |
|---|---|
| Starting from Day 1 | `grocery-jira-mvp-only.csv` (MVP only, 361 issues), then `grocery-services-jira-import.csv` |
| Already imported the full main backlog | `grocery-services-jira-import.csv`, then close the `EP-W*` epics and their `F-*` stories as duplicates |
| Only want the MVP for now | `grocery-jira-mvp-only.csv`; import this tab's file after launch |

Import works exactly like the [main backlog](../jira/import.md): CSV import in the Jira UI with the same
column mapping, or the API script:

```bash
python3 tools/jira_create.py --project GRO --dry-run --csv docs/assets/jira/grocery-services-jira-import.csv
```

```bash
python3 tools/jira_create.py --project GRO --csv docs/assets/jira/grocery-services-jira-import.csv --only-epic SVC-promotion
```

`--only-epic` creates one guide at a time, which is handy if you add each service's backlog at the start
of its sprint.

## Every epic

| Epic | Guide | Feature stories | Step stories | Sub-tasks | Issues |
|---|---|---|---|---|---|
| `TH-platform` | [Week 21 · Platform & login](theme-platform.md) | 4 | 5 | 9 | 19 |
| `SVC-promotion` | [Week 22 · promotion-service](promotion.md) | 5 | 5 | 15 | 26 |
| `SVC-wallet-ledger` | [Week 23 · wallet-ledger-service](wallet-ledger.md) | 7 | 5 | 13 | 26 |
| `SVC-returns` | [Week 24 · returns-service](returns.md) | 3 | 5 | 10 | 19 |
| `SVC-review-rating` | [Week 24 · review-rating-service](review-rating.md) | 5 | 5 | 10 | 21 |
| `SVC-support` | [Week 25 · support-service](support.md) | 5 | 5 | 10 | 21 |
| `TH-engagement` | [Week 26 · Engagement](theme-engagement.md) | 9 | 5 | 9 | 24 |
| `TH-cms-campaigns` | [Week 27 · CMS & campaigns](theme-cms-campaigns.md) | 7 | 5 | 9 | 22 |
| `SVC-seller` | [Weeks 28–29 · seller-service](seller.md) | 15 | 8 | 16 | 40 |
| `SVC-fulfillment` | [Week 30 · fulfillment-service](fulfillment.md) | 10 | 5 | 10 | 26 |
| `SVC-settlement` | [Week 31 · settlement-service](settlement.md) | 7 | 5 | 11 | 24 |
| `TH-riders` | [Week 32 · Riders at scale](theme-riders.md) | 7 | 5 | 7 | 20 |
| `SVC-search` | [Week 33 · search-service](search.md) | 3 | 5 | 10 | 19 |
| `SVC-subscription` | [Week 34 · subscription-service](subscription.md) | 3 | 5 | 9 | 18 |
| `SVC-recommendation` | [Week 35 · recommendation-service](recommendation.md) | 4 | 5 | 9 | 19 |
| `SVC-loyalty` | [Week 36 · loyalty-service](loyalty.md) | 4 | 5 | 8 | 18 |
| `SVC-recipe` | [Week 37 · recipe-service](recipe.md) | 1 | 5 | 6 | 13 |
| `SVC-analytics` | [Week 38 · analytics-service](analytics.md) | 3 | 5 | 8 | 17 |
| `SVC-assistant` | [Weeks 39–40 · assistant-service](assistant.md) | 4 | 6 | 12 | 23 |
| `SVC-bff` | [Week 41 · BFFs](bff.md) | 4 | 5 | 6 | 16 |
| `TH-b2b-ads` | [Week 42 · B2B & ads](theme-b2b-ads.md) | 4 | 5 | 8 | 18 |
| `TH-localisation-fraud` | [Week 43 · Localisation & fraud](theme-localisation-fraud.md) | 3 | 5 | 7 | 16 |
| `TH-multi-city` | [Week 44 · Multi-city scale-out](theme-multi-city.md) | 3 | 5 | 8 | 17 |
| **Total** | **23 guides** | **120** | **119** | **220** | **482** |

## Regenerate it

The deploy workflow regenerates both files on every push. To do it by hand:

```bash
python3 tools/build_jira_csv.py && python3 tools/build_services_jira_csv.py
```

The script stops with an error if a Later feature from the catalog is missing from every guide or on two of
them, is placed in the wrong week, or isn't built by exactly one step. When you change a guide, change
the catalog too.
