# Week 44 · Multi-city scale-out

<div class="gp-banner" markdown>
**From one city to many.** Opening new cities and many more stores means partitioning data by city or
store, read replicas for browsing, per-city configuration, and proving you can survive losing a whole
region.
</div>

| | |
|---|---|
| **Type** | Growth theme (all services) |
| **Service** | all services, infrastructure |
| **Build** | Week 44 |
| **Owns** | nothing new; changes how data and traffic are spread |
| **Database** | all (partitioning, replicas) |
| **Depends on** | analytics (capacity planning), infrastructure as code (Terraform, Helm) |
| **Jira epic** | `TH-multi-city` |

## Features

No catalog IDs; these are **proposed** platform features (`NEW-MC-…`).

| ID | Feature | Acceptance criteria |
|---|---|---|
| NEW-MC-01 | Launch a new city from configuration | Given a new city's stores, zones, prices, and catalog range, when ops runs the city launch checklist, then the city goes live with no code change |
| NEW-MC-02 | Data partitioning and read replicas | Given 10× the current orders, when load-tested, then browse traffic is served from read replicas and the largest tables are partitioned by city or month, with p95 latency within targets |
| NEW-MC-03 | Disaster recovery | Given the primary region is lost, when the DR runbook is followed, then the platform is serving orders from the second region within the agreed recovery time, with data loss within the agreed recovery point |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### City as configuration
- City entity in serviceability (timezone, tax state, launch status); per-city settings for fees, slots, and payment methods.
- A city launch checklist in the console.

**Features:** NEW-MC-01

<div class="gp-done" markdown>**Done when:** a test city is launched on staging from the console alone.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Partitioning & replicas
- Partition the biggest tables (orders, order lines, stock movements, ledger postings) by month with PostgreSQL declarative partitioning; Kafka keys by store id.
- Read replicas for catalog, pricing, and search-heavy reads; route read-only transactions to replicas.

**Features:** NEW-MC-02

<div class="gp-done" markdown>**Done when:** a k6 test at 10× current load meets p95 targets with browse reads on replicas.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Capacity & cost
- Per-service capacity model from analytics (requests per order × orders); autoscaling limits per city peak; cost dashboard per city.

<div class="gp-done" markdown>**Done when:** every service has documented min/max replicas and a cost per 1,000 orders.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Disaster recovery drill
- Cross-region database replicas and backups, infrastructure as code for the second region, DNS failover; written runbook.
- Run a full drill on staging, then a timed game day.

**Features:** NEW-MC-03

<div class="gp-done" markdown>**Done when:** the drill restores service in the second region within the target recovery time.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Review & next year
- Review the year: metrics, incidents, costs, ADRs. Update the functionality catalog and plan the next 6 months.

<div class="gp-done" markdown>**Done when:** the next half-year plan is in Jira with epics and the ADRs are up to date.</div>
</div>

## Jira

Epic `TH-multi-city` · one story per proposed feature · stories `TH-multi-city-T1` … `T5` with sub-tasks.
Labels: `growth`, `svc-platform`, `week-44`, `sprint-22`.
