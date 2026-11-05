# New Service Checklist (Definition of Done)

Go through this for **every** microservice before you call it done.

## Code
- [ ] Copied from `service-template`, package renamed (`com.grocery.<service>`)
- [ ] Hexagonal layers: `domain` has no Spring/JPA imports; ArchUnit test is green
- [ ] Constructor injection only; records for DTOs and value objects
- [ ] Money uses the `Money` type (paise); no `double` anywhere

## Data
- [ ] Own database/schema; Flyway `V1__init.sql`; no foreign keys to other services
- [ ] `created_at`, `updated_at` (`TIMESTAMPTZ`), `version` on mutable aggregates
- [ ] Indexes for every query in the API

## API & events
- [ ] OpenAPI spec matches the implementation
- [ ] Errors are `ProblemDetail`; mutating endpoints accept `Idempotency-Key`
- [ ] Events go through the outbox; consumers are idempotent; DLQ configured

## Security
- [ ] OAuth2 resource server; `@PreAuthorize` on sensitive endpoints
- [ ] Tests for 401 / 403 / 200 and for "can't read another user's data"

## Tests
- [ ] UNIT tests for domain rules
- [ ] SLICE tests (`@WebMvcTest`, `@DataJpaTest`)
- [ ] IT tests with Testcontainers (`@ServiceConnection`)
- [ ] CONTRACT tests for APIs other services call

## Operations
- [ ] Health/readiness probes; metrics and traces visible in Grafana
- [ ] Dockerfile; CI job green; Helm values; config via env vars / secrets
- [ ] README: what it owns, how to run it, its APIs and events
