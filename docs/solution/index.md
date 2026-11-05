# Solution: How to Implement It, Day by Day

<div class="gp-banner" markdown>
The [Plan](../plan/index.md) tab says **what** to do each day. This tab shows **how**: the steps,
commands, and starter code for every day, and how to check that it works. Keep both open side by side.
</div>

## How each day is laid out

| Part | What it gives you |
|---|---|
| **Features** | The [catalog](../blueprint/functionality.md) IDs that day delivers. Use them in Jira and in commit messages. |
| **Steps** | The order to work in |
| **Code** | Starter code you adapt, written for Java 25 · Spring Boot 4 · Angular · Flutter |
| **Verify** | A command or check that proves the day's "Done when" |

!!! warning "Starter code, not copy-paste-and-forget"
    The snippets show the **shape** of a correct solution: the right patterns, annotations, and SQL. Read
    them, type them yourself, and adapt them. Pin exact dependency versions in
    `gradle/libs.versions.toml` / `package.json` / `pubspec.yaml` on the day you start.

## Repository layout you'll end up with

```text
grocery-app/
├── build-logic/                  # Gradle convention plugins (java, service, library)
├── gradle/libs.versions.toml     # all versions in one place
├── platform/
│   ├── platform-core/            # Money, ProblemDetail handler, idempotency, correlation id
│   ├── platform-outbox/          # transactional outbox + relay
│   └── platform-test-support/    # Testcontainers base, JWT minting
├── services/
│   ├── service-template/         # copy-me
│   ├── api-gateway/  identity-service/  catalog-service/  serviceability-service/
│   ├── pricing-service/  inventory-service/  cart-service/  payment-service/
│   ├── order-service/  checkout-orchestrator/  delivery-service/  notification-service/
│   └── search-service/  … (growth services)
├── apps/
│   ├── web/                      # Angular workspace: customer-web, admin-console, ui lib
│   ├── customer_app/             # Flutter
│   └── rider_app/                # Flutter
├── infra/
│   ├── local/                    # docker-compose, init SQL, Keycloak realm
│   ├── helm/  terraform/  argocd/
├── docs/                         # vision, ADRs, specs, daily logs (this playbook too)
└── .github/workflows/
```

## Phases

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

After launch: [Weeks 21–44](phase-11-growth.md).
