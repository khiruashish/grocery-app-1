# Phase 4 · Foundations (Days 16–25)

<div class="gp-banner" markdown>
**Goal:** build the plumbing *once* so every service gets it for free. **Output:** a monorepo, a local
docker stack, shared libraries, a template service, CI, observability, and the gateway.
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>16</span>

### Monorepo & Gradle build
- Lay out the repo: `platform/`, `services/`, `apps/web/`, `apps/mobile/`, `infra/`, `docs/`.
- Set up Gradle (Kotlin DSL) with a **version catalog** (`gradle/libs.versions.toml`) and convention
  plugins in `build-logic/`.
- Add Spotless formatting, `.editorconfig`, a PR template, and branch protection on `main`.

<div class="gp-done" markdown>**Done when:** `./gradlew build` passes on an empty multi-module project.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>17</span>

### Local stack with docker-compose
- Run PostgreSQL (+PostGIS), Redis, Kafka (KRaft), Keycloak, OpenSearch, MinIO, and Mailpit.
- Add an init script that creates one database per service.
- Add a `Makefile` with `make up`, `make down`, and `make logs`.

<div class="gp-done" markdown>**Done when:** `make up` starts everything healthy in under 2 minutes.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>18</span>

### Shared library: platform-core
- A `Money` value object (long paise + currency), with unit tests for rounding and GST splits.
- A global exception handler that returns `ProblemDetail`.
- An idempotency-key filter with a store, plus correlation-id propagation.

<div class="gp-done" markdown>**Done when:** `platform-core` is published to the build with at least 90%
unit test coverage.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>19</span>

### Shared library: transactional outbox
- `outbox_event` table + `OutboxPublisher` that writes the event in the same transaction as the business
  change.
- A relay that polls unpublished rows and sends them to Kafka (or use Debezium CDC later).
- Topic naming helper and event envelope.

<div class="gp-done" markdown>**Done when:** a Testcontainers test proves an event is published if and
only if the transaction commits.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>20</span>

### Security baseline
- A Keycloak realm with clients for web, mobile, and admin, and roles CUSTOMER, RIDER, OPS, and ADMIN.
- Shared Spring Security config: an OAuth2 resource server with JWT validation.
- A test helper that mints JWTs for tests.
- **Review day:** check Days 16–20.

<div class="gp-done" markdown>**Done when:** a sample endpoint returns 401 without a token, 403 with the
wrong role, and 200 with the right one.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>21</span>

### The service template
- `services/service-template` with the hexagonal packages `domain/`, `application/`, `infrastructure/`,
  `api/`, and `config/`.
- **ArchUnit** tests that enforce the layering.
- A Flyway migration, a health endpoint, a Testcontainers base test with `@ServiceConnection`, and a
  Dockerfile.

<div class="gp-done" markdown>**Done when:** copying the template and renaming the package gives you a
working service in 10 minutes.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>22</span>

### CI with GitHub Actions
- Workflow: build → unit tests → integration tests (Testcontainers) → dependency scan → Docker image
  build.
- Only build services that changed (path filters).
- Run checks on every PR, and push images on merge to `main`.

<div class="gp-done" markdown>**Done when:** a PR shows green checks and a red check blocks the merge.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>23</span>

### Observability
- OpenTelemetry for traces and metrics, structured JSON logs carrying the trace id.
- Prometheus + Grafana + Tempo (or Jaeger) in docker-compose.
- A starter dashboard: request rate, errors, p95 latency, and Kafka lag.

<div class="gp-done" markdown>**Done when:** one request is visible as a trace across two services.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>24</span>

### API gateway
- Spring Cloud Gateway: routes per service, JWT check, CORS, and Redis-backed rate limiting (with a strict
  limit on OTP).
- Pass a correlation id downstream.

<div class="gp-done" markdown>**Done when:** every service is reachable through `localhost:8080/api/v1/...`.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>25</span>

### Frontend skeletons & foundations review 🧱
- `ng new` the customer web app and the admin console. Flutter: `flutter create` the customer app and
  the rider app.
- Each app calls one mock endpoint and shows the result.
- **Review:** demo the whole foundation and update the plan.

<div class="gp-done" markdown>**Done when:** 🧱 **the foundations are ready.** All four apps run, and the
template service passes CI.</div>
</div>
