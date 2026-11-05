# Phase 10 · Launch (Days 93–100)

<div class="gp-banner" markdown>
**Goal:** make it safe, fast, observable, and live. Launch **small**: one city, a few pincodes, one
dark store, invited users. Then grow.
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>93</span>

### Security review
- Go through the OWASP Top 10 and the OWASP API Top 10; check each service's role matrix and that users can't read other users' data (IDOR tests).
- Dependency and container scans (OWASP Dependency-Check / Trivy); move secrets to a secrets manager.
- OTP abuse protection, payment webhook signature checks, and no card data in logs.
- **Audit log** of admin actions; **delete account / download my data** (DPDP Act); encryption at rest.

<div class="gp-done" markdown>**Done when:** no high or critical findings remain open.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>94</span>

### Load testing
- k6 scripts: browse (1k users), search, add-to-cart, and checkout at 3× the expected peak.
- Find the bottleneck, then tune DB indexes, connection pools, Redis caching, and Kafka partitions.

<div class="gp-done" markdown>**Done when:** p95 latency targets from Day 4 are met at 3× peak.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>95</span>

### Observability & alerts
- Dashboards: orders/minute, checkout success %, payment failures, delivery time, Kafka lag.
- Alerts (with an on-call phone) for checkout success < 95%, error rate > 1%, and DLQ not empty.
- Runbooks: payment gateway down, Kafka lag, DB failover.
- Product analytics events (`view_item`, `add_to_cart`, `begin_checkout`, `purchase`) with Firebase Analytics.

<div class="gp-done" markdown>**Done when:** a deliberately broken service triggers an alert within 5 minutes.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>96</span>

### Cloud infrastructure
- Terraform: VPC, EKS, RDS PostgreSQL, ElastiCache, MSK, OpenSearch, S3 + CloudFront, ECR.
- A Helm chart per service (shared library chart) and ArgoCD app-of-apps.
- **Watch costs:** set AWS budgets and alerts before you apply anything.

<div class="gp-done" markdown>**Done when:** `terraform plan` is reviewed and staging is up.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>97</span>

### Staging deploy & full E2E
- Deploy everything to staging through CI → ECR → ArgoCD.
- Run the Playwright, Flutter integration, and API E2E suites against staging; test a DB backup restore.

<div class="gp-done" markdown>**Done when:** all E2E suites are green on staging and the restore works.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>98</span>

### Real data & operations
- Load the real catalog (500–2,000 SKUs with photos), store, zones, slots, prices, and stock.
- Switch to production payment-gateway and SMS credentials (after KYC); GST invoice format; legal pages (terms, privacy, refunds).
- Grievance officer details on the legal pages (required in India).

<div class="gp-done" markdown>**Done when:** a real ₹1 order works in production (refund it afterwards).</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>99</span>

### Beta / UAT
- 20–50 friends and family place real orders for a day; watch the dashboards live.
- Fix the top bugs. Write down everything confusing; that list is your post-launch backlog.

<div class="gp-done" markdown>**Done when:** 10 consecutive real orders are delivered with no manual fixes.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>100</span>

### Go-live 🚀
- Go-live checklist: backups, alerts, on-call, rollback plan, support phone/WhatsApp, rider briefing.
- Promote the apps from test tracks to production in the Play Store and App Store.
- Announce in your launch pincodes, and celebrate.

<div class="gp-done" markdown>**Done when:** 🚀 **launched.** Real customers are ordering. Next stop: [growth](phase-11-growth.md).</div>
</div>

