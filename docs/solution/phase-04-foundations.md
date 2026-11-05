# Solution · Phase 4 · Foundations (Days 16–25)

<div class="gp-banner" markdown>
Build the plumbing **once**. Everything here is reused by every service, so take your time and write the
tests now.
</div>

## Day 16 · Monorepo & Gradle build

**Features:** platform / enabling work (no catalog feature)

**Steps**

1. Create the folders from the [layout](index.md#repository-layout-youll-end-up-with).
2. Generate the wrapper with `gradle wrapper`, then add the settings, version catalog, and convention plugins.

```kotlin title="settings.gradle.kts"
rootProject.name = "grocery-app"
pluginManagement { includeBuild("build-logic") }
dependencyResolutionManagement { repositories { mavenCentral() } }

include(":platform:platform-core", ":platform:platform-outbox", ":platform:platform-test-support")
include(":services:service-template")
// add each service here as you create it
```

```toml title="gradle/libs.versions.toml"
[versions]
springBoot = "4.1.0"          # check start.spring.io for the latest 4.x
archunit = "1.4.2"
testcontainers = "2.0.5"      # match the version Spring Boot manages

[libraries]
spring-boot-gradle-plugin = { module = "org.springframework.boot:spring-boot-gradle-plugin", version.ref = "springBoot" }
archunit-junit5 = { module = "com.tngtech.archunit:archunit-junit5", version.ref = "archunit" }
```

```kotlin title="build-logic/src/main/kotlin/grocery.service-conventions.gradle.kts"
import org.springframework.boot.gradle.plugin.SpringBootPlugin
plugins { java; id("org.springframework.boot") }

java { toolchain { languageVersion = JavaLanguageVersion.of(25) } }
val libs = extensions.getByType<VersionCatalogsExtension>().named("libs")

dependencies {
    implementation(platform(SpringBootPlugin.BOM_COORDINATES))
    implementation("org.springframework.boot:spring-boot-starter-webmvc")
    implementation("org.springframework.boot:spring-boot-starter-actuator")
    implementation("org.springframework.boot:spring-boot-starter-validation")
    implementation("org.springframework.boot:spring-boot-starter-oauth2-resource-server")
    testImplementation("org.springframework.boot:spring-boot-starter-test")
    testImplementation("org.springframework.security:spring-security-test")
    testImplementation(libs.findLibrary("archunit-junit5").get())
}
tasks.withType<Test> { useJUnitPlatform() }
```

```properties title="every service: application.properties"
spring.threads.virtual.enabled=true
spring.mvc.problemdetails.enabled=true
```

!!! success "Verify"
    `./gradlew build` is green on an empty project.

## Day 17 · Local stack with docker-compose

**Features:** platform / enabling work (no catalog feature)

```yaml title="infra/local/docker-compose.yml"
services:
  postgres:
    image: postgis/postgis:17-3.5
    environment: { POSTGRES_USER: grocery, POSTGRES_PASSWORD: grocery }
    ports: ["5432:5432"]
    volumes: ["./init:/docker-entrypoint-initdb.d"]
    healthcheck: { test: ["CMD", "pg_isready", "-U", "grocery"], interval: 5s }
  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]
  kafka:
    image: apache/kafka:4.1.0          # KRaft mode by default, no ZooKeeper
    ports: ["9092:9092"]
  keycloak:
    image: quay.io/keycloak/keycloak:26.4
    command: start-dev --import-realm
    environment: { KC_BOOTSTRAP_ADMIN_USERNAME: admin, KC_BOOTSTRAP_ADMIN_PASSWORD: admin }
    ports: ["8180:8080"]
    volumes: ["./keycloak:/opt/keycloak/data/import"]
  opensearch:
    image: opensearchproject/opensearch:3
    environment: { discovery.type: single-node, DISABLE_SECURITY_PLUGIN: "true" }
    ports: ["9200:9200"]
  minio:
    image: minio/minio
    command: server /data --console-address ":9001"
    ports: ["9000:9000", "9001:9001"]
  mailpit:
    image: axllent/mailpit
    ports: ["8025:8025", "1025:1025"]
```

```sql title="infra/local/init/01-databases.sql"
CREATE DATABASE identity;  CREATE DATABASE catalog;   CREATE DATABASE serviceability;
CREATE DATABASE pricing;   CREATE DATABASE inventory; CREATE DATABASE cart;
CREATE DATABASE payment;   CREATE DATABASE orders;    CREATE DATABASE checkout;
CREATE DATABASE delivery;  CREATE DATABASE notification;
\c serviceability
CREATE EXTENSION IF NOT EXISTS postgis;
```

```makefile title="Makefile"
up:   ; docker compose -f infra/local/docker-compose.yml up -d
down: ; docker compose -f infra/local/docker-compose.yml down
logs: ; docker compose -f infra/local/docker-compose.yml logs -f
```

!!! success "Verify"
    After `make up`, `docker compose ps` shows everything healthy, and `psql -h localhost -U grocery -l`
    lists 11 databases.

## Day 18 · Shared library: platform-core

**Features:** `PLT-003`

```java title="platform-core: Money.java"
public record Money(long paise, Currency currency) implements Comparable<Money> {
    public static final Currency INR = Currency.getInstance("INR");
    public Money { Objects.requireNonNull(currency); }
    public static Money inr(long paise) { return new Money(paise, INR); }
    public static Money rupees(String rupees) {       // "49.50" → 4950
        return inr(new BigDecimal(rupees).movePointRight(2).longValueExact());
    }
    public Money plus(Money o)  { same(o); return new Money(Math.addExact(paise, o.paise), currency); }
    public Money minus(Money o) { same(o); return new Money(Math.subtractExact(paise, o.paise), currency); }
    public Money times(int qty) { return new Money(Math.multiplyExact(paise, qty), currency); }
    /** basisPoints: 500 = 5%. Rounds half-up to the nearest paisa. */
    public Money percent(int basisPoints) {
        return inr(BigDecimal.valueOf(paise).multiply(BigDecimal.valueOf(basisPoints))
                .divide(BigDecimal.valueOf(10_000), 0, RoundingMode.HALF_UP).longValueExact());
    }
    private void same(Money o) { if (!currency.equals(o.currency)) throw new IllegalArgumentException("currency mismatch"); }
    @Override public int compareTo(Money o) { same(o); return Long.compare(paise, o.paise); }
}
```

```java title="platform-core: GlobalExceptionHandler.java"
@RestControllerAdvice
public class GlobalExceptionHandler {
    @ExceptionHandler(DomainException.class)
    ProblemDetail domain(DomainException ex) {
        var pd = ProblemDetail.forStatusAndDetail(HttpStatus.valueOf(ex.status()), ex.getMessage());
        pd.setType(URI.create("https://grocery.example/problems/" + ex.code()));
        pd.setTitle(ex.title());
        ex.extra().forEach(pd::setProperty);
        return pd;
    }
}
```

```java title="platform-core: IdempotencyFilter.java (idea)"
// For POST/PUT/PATCH with an Idempotency-Key header:
// 1. INSERT INTO idempotency_key(key, request_hash, status) VALUES (...) ON CONFLICT DO NOTHING
// 2. If the row already existed: same hash + completed → replay the stored response;
//    same hash + in progress → 409; different hash → 422
// 3. Otherwise run the request, then store the status + body for 24 h
```

!!! success "Verify"
    `./gradlew :platform:platform-core:test` passes, including `MoneyTest` for `rupees("0.10").plus(rupees("0.20"))` = 30 paise.

## Day 19 · Shared library: transactional outbox

**Features:** `PLT-004`

```java title="platform-outbox: OutboxPublisher.java"
@Component
public class OutboxPublisher {
    private final JdbcClient jdbc;
    private final JsonMapper json;                     // Jackson 3 (tools.jackson.databind)
    public OutboxPublisher(JdbcClient jdbc, JsonMapper json) { this.jdbc = jdbc; this.json = json; }

    /** Must be called inside the business transaction: the event commits or rolls back with it. */
    @Transactional(propagation = Propagation.MANDATORY)
    public void publish(String aggregateType, UUID aggregateId, String eventType, Object payload) {
        jdbc.sql("""
            INSERT INTO outbox_event(id, aggregate_type, aggregate_id, event_type, payload)
            VALUES (?, ?, ?, ?, ?::jsonb)""")
            .params(Ids.newId(), aggregateType, aggregateId, eventType, json.writeValueAsString(payload))
            .update();
    }
}
```

```java title="platform-outbox: OutboxRelay.java"
@Component
class OutboxRelay {
    private final JdbcClient jdbc; private final KafkaTemplate<String, String> kafka;
    OutboxRelay(JdbcClient jdbc, KafkaTemplate<String, String> kafka) { this.jdbc = jdbc; this.kafka = kafka; }

    @Scheduled(fixedDelay = 500)
    @Transactional
    public void relay() {
        var rows = jdbc.sql("""
            SELECT id, aggregate_id, event_type, payload::text AS payload FROM outbox_event
            WHERE published_at IS NULL ORDER BY created_at LIMIT 100
            FOR UPDATE SKIP LOCKED""").query().listOfRows();   // safe with several service replicas
        for (var r : rows) {
            String topic = "grocery." + r.get("event_type") + ".v1";      // e.g. grocery.order.order.placed.v1
            kafka.send(topic, r.get("aggregate_id").toString(), (String) r.get("payload")).join();
            jdbc.sql("UPDATE outbox_event SET published_at = now() WHERE id = ?").param(r.get("id")).update();
        }
    }
}
```

!!! success "Verify"
    A Testcontainers test: publish inside a transaction that throws → no Kafka message; commit → exactly one.

## Day 20 · Security baseline

**Features:** `ADM-001`, `PLT-002`

**Steps**

1. In Keycloak (http://localhost:8180), create realm `grocery`, clients `customer-web`, `customer-app`,
   `admin-console`, `rider-app` (public + PKCE), and realm roles `CUSTOMER RIDER OPS ADMIN SUPPORT FINANCE`.
2. Add a mapper so the access token has a `roles` claim. Export the realm to `infra/local/keycloak/grocery-realm.json`.
3. Add the shared `SecurityConfig`.

```java title="config/SecurityConfig.java (every service)"
@Configuration
@EnableMethodSecurity
public class SecurityConfig {
    @Bean
    SecurityFilterChain filterChain(HttpSecurity http) throws Exception {
        http.authorizeHttpRequests(a -> a
                .requestMatchers("/actuator/health/**", "/actuator/prometheus").permitAll()
                .requestMatchers(HttpMethod.GET, "/api/v1/products/**", "/api/v1/categories/**").permitAll()
                .anyRequest().authenticated())
            .oauth2ResourceServer(o -> o.jwt(j -> j.jwtAuthenticationConverter(rolesConverter())))
            .sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
            .csrf(CsrfConfigurer::disable);
        return http.build();
    }
    private JwtAuthenticationConverter rolesConverter() {
        var roles = new JwtGrantedAuthoritiesConverter();
        roles.setAuthoritiesClaimName("roles"); roles.setAuthorityPrefix("ROLE_");
        var c = new JwtAuthenticationConverter(); c.setJwtGrantedAuthoritiesConverter(roles); return c;
    }
}
```

```properties
spring.security.oauth2.resourceserver.jwt.issuer-uri=http://localhost:8180/realms/grocery
```

```java title="test"
@Test void adminOnly() throws Exception {
    mvc.perform(post("/api/v1/products")).andExpect(status().isUnauthorized());
    mvc.perform(post("/api/v1/products").with(jwt().authorities(new SimpleGrantedAuthority("ROLE_CUSTOMER"))))
       .andExpect(status().isForbidden());
}
```

!!! success "Verify"
    The 401 / 403 / 200 tests pass.

## Day 21 · The service template

**Features:** platform / enabling work (no catalog feature)

```text
services/service-template/src/main/java/com/grocery/template/
├── domain/          Greeting.java, GreetingRepository.java (port interface)
├── application/     GreetingService.java (@Service, @Transactional)
├── infrastructure/  JpaGreetingRepository.java (implements the port)
├── api/             GreetingController.java, GreetingResponse.java (record)
└── config/          SecurityConfig.java
```

```java title="ArchitectureTest.java (copy unchanged into every service)"
@AnalyzeClasses(packages = "com.grocery", importOptions = ImportOption.DoNotIncludeTests.class)
class ArchitectureTest {
    @ArchTest static final ArchRule domainIsPure = noClasses().that().resideInAPackage("..domain..")
        .should().dependOnClassesThat().resideInAnyPackage("org.springframework..", "jakarta.persistence..");
    @ArchTest static final ArchRule layers = layeredArchitecture().consideringOnlyDependenciesInLayers()
        .withOptionalLayers(true)
        .layer("Api").definedBy("..api..").layer("Application").definedBy("..application..")
        .layer("Domain").definedBy("..domain..").layer("Infrastructure").definedBy("..infrastructure..")
        .whereLayer("Api").mayNotBeAccessedByAnyLayer()
        .whereLayer("Application").mayOnlyBeAccessedByLayers("Api", "Infrastructure")
        .whereLayer("Infrastructure").mayNotBeAccessedByAnyLayer();
}
```

```java title="Testcontainers base test"
@SpringBootTest
@Testcontainers
abstract class IntegrationTest {
    @Container @ServiceConnection
    static PostgreSQLContainer postgres = new PostgreSQLContainer("postgis/postgis:17-3.5")
            .asCompatibleSubstituteFor("postgres");
}
```

```bash title="new service in 10 minutes"
cp -r services/service-template services/identity-service
grep -rl 'com.grocery.template' services/identity-service | xargs sed -i 's/com.grocery.template/com.grocery.identity/g'
mv services/identity-service/src/main/java/com/grocery/template services/identity-service/src/main/java/com/grocery/identity
# + add include(":services:identity-service") to settings.gradle.kts
```

!!! success "Verify"
    Add `import jakarta.persistence.Entity;` to a domain class: ArchUnit fails. Remove it: green.

## Day 22 · CI with GitHub Actions

**Features:** `PLT-006`

```yaml title=".github/workflows/ci.yml"
name: ci
on: { pull_request: {}, push: { branches: [main] } }
jobs:
  backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with: { distribution: temurin, java-version: "25", cache: gradle }
      - run: ./gradlew build --no-daemon        # unit + Testcontainers ITs (Docker is available on ubuntu runners)
      - uses: actions/upload-artifact@v4
        if: failure()
        with: { name: test-reports, path: "**/build/reports/tests" }
  web:
    runs-on: ubuntu-latest
    defaults: { run: { working-directory: apps/web } }
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: 22, cache: npm, cache-dependency-path: apps/web/package-lock.json }
      - run: npm ci && npm run lint && npm test -- --watch=false && npm run build
  mobile:
    runs-on: ubuntu-latest
    defaults: { run: { working-directory: apps/customer_app } }
    steps:
      - uses: actions/checkout@v4
      - uses: subosito/flutter-action@v2
        with: { channel: stable }
      - run: flutter pub get && flutter analyze && flutter test
```

Then in GitHub → Settings → Branches, protect `main`: require a PR and the `backend` check.

!!! success "Verify"
    Push a PR with a failing test: the merge button is blocked.

## Day 23 · Observability

**Features:** `PLT-005`

```kotlin title="service-conventions: add"
implementation(platform("io.opentelemetry.instrumentation:opentelemetry-instrumentation-bom:2.29.0"))
implementation("io.opentelemetry.instrumentation:opentelemetry-spring-boot-starter")
runtimeOnly("io.micrometer:micrometer-registry-prometheus")
```

```properties
otel.exporter.otlp.endpoint=http://localhost:4318
otel.service.name=${spring.application.name}
management.endpoints.web.exposure.include=health,info,prometheus
logging.structured.format.console=ecs
```

Add `otel/opentelemetry-collector`, `prom/prometheus`, `grafana/tempo`, and `grafana/grafana` to docker-compose,
and provision Grafana with Prometheus and Tempo data sources.

!!! success "Verify"
    Call service A, which calls B. Grafana → Explore → Tempo shows one trace with spans from both.

## Day 24 · API gateway

**Features:** `CUS-006`, `PLT-001`

```yaml title="api-gateway: application.yml (Spring Cloud Gateway, WebFlux)"
spring:
  cloud:
    gateway:
      server:
        webflux:
          routes:
            - id: identity
              uri: http://localhost:8081
              predicates: [ "Path=/api/v1/auth/**,/api/v1/users/**" ]
              filters:
                - name: RequestRateLimiter
                  args: { redis-rate-limiter.replenishRate: 1, redis-rate-limiter.burstCapacity: 3, key-resolver: "#{@ipKeyResolver}" }
            - id: catalog
              uri: http://localhost:8082
              predicates: [ "Path=/api/v1/products/**,/api/v1/categories/**" ]
          globalcors:
            cors-configurations:
              "[/**]": { allowedOrigins: "http://localhost:4200", allowedMethods: "*", allowedHeaders: "*" }
```

```java
@Bean KeyResolver ipKeyResolver() {
    return ex -> Mono.just(Objects.requireNonNull(ex.getRequest().getRemoteAddress()).getAddress().getHostAddress());
}
```

!!! success "Verify"
    The 4th `POST /api/v1/auth/otp` within a few seconds returns **429**.

## Day 25 · Frontend skeletons & foundations review

**Features:** platform / enabling work (no catalog feature)

```bash
cd apps && npx @angular/cli new web --create-application=false && cd web
```

```bash
npx ng generate application customer-web --ssr && npx ng generate application admin-console && npx ng generate library ui
```

```bash
cd ../ && flutter create --org com.grocery --platforms android,ios customer_app && flutter create --org com.grocery --platforms android,ios rider_app
```

```dart title="customer_app/lib/main.dart (smoke)"
void main() => runApp(const MaterialApp(home: HealthPage()));
class HealthPage extends StatelessWidget {
  const HealthPage({super.key});
  @override
  Widget build(BuildContext context) => Scaffold(
        body: Center(child: FutureBuilder(
          future: http.get(Uri.parse('http://10.0.2.2:4010/api/v1/categories')), // Android emulator → host
          builder: (c, s) => Text(s.hasData ? 'API OK (${s.data!.statusCode})' : 'Loading…'),
        )),
      );
}
```

!!! success "Verify"
    🧱 All four apps start, and the template service is green in CI. Tag `foundations-v1`.
