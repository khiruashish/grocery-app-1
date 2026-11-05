# Tech Stack & Tools

<div class="gp-banner" markdown>
**Rule of thumb:** use the **latest LTS / stable** version of each tool on the day you start, and pin it in
one place (`gradle/libs.versions.toml`, `package.json`, `pubspec.yaml`). Don't mix versions across services.
</div>

## Core stack

| Layer | Choice | Why |
|---|---|---|
| Language | **Java 25 LTS** (Java 21 LTS also works) | Virtual threads, records, sealed types, pattern matching |
| Framework | **Spring Boot 4** (Spring Framework 7) | Mature, OAuth2 resource server, Spring Data, Testcontainers support |
| Build | **Gradle (Kotlin DSL)** + version catalog | One place for versions; convention plugins shared by every service |
| Web app | **Angular** (latest stable) + Angular Material | Customer web, seller portal, admin console |
| Mobile | **Flutter** (latest stable) | One codebase for Android + iOS: customer app and rider app |
| Source control | **Git** + GitHub | Monorepo, trunk-based, PR per story |

## Data & messaging

| Need | Choice |
|---|---|
| Transactional data | **PostgreSQL** (one database per service) |
| Geo (delivery zones) | **PostGIS** extension |
| Cache, cart, sessions | **Redis** |
| Events between services | **Kafka** (KRaft mode, no ZooKeeper) |
| Product search | **OpenSearch** (or Elasticsearch) |
| Images | **S3** (MinIO locally) + CDN |
| Schema migrations | **Flyway** (never hand-edit a schema) |

## Platform & operations

| Need | Choice |
|---|---|
| Login / tokens | **Keycloak** locally → AWS Cognito (or Keycloak) in cloud |
| Containers | **Docker** + docker-compose for local dev |
| Orchestration | **Kubernetes** (EKS) + Helm + ArgoCD |
| CI/CD | **GitHub Actions** |
| Observability | OpenTelemetry → Prometheus, Grafana, Tempo/Jaeger, Loki |
| Testing | JUnit 5, AssertJ, **Testcontainers**, ArchUnit, Pact, Playwright, k6 |
| Payments (India) | Razorpay / Cashfree / PayU sandbox (UPI, cards, net-banking) |
| SMS / push | MSG91 / Twilio · Firebase Cloud Messaging |

## Install on Day 1

- [ ] JDK 25 (via SDKMAN: `sdk install java 25-tem`)
- [ ] IntelliJ IDEA or VS Code
- [ ] Docker Desktop (or Docker Engine + Compose)
- [ ] Node.js LTS + Angular CLI (`npm i -g @angular/cli`)
- [ ] Flutter SDK + Android Studio (Android emulator); Xcode on a Mac for iOS
- [ ] Git + a GitHub account; set up SSH keys
- [ ] Python 3 + `pip install -r requirements.txt` (to run this playbook with MkDocs)
- [ ] A diagramming tool (draw.io / Excalidraw), or Mermaid in Markdown
