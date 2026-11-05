# Architecture Decision Record (ADR)

Save as `docs/adr/NNNN-short-title.md`. ADRs are **never deleted**. To change a decision, write a new ADR
that supersedes the old one.

```markdown
# ADR-0003: Use an orchestrated saga for checkout

- Status: Accepted          (Proposed / Accepted / Superseded by ADR-00NN)
- Date: YYYY-MM-DD

## Context
Checkout touches inventory, pricing, payment and order — four databases.
Distributed transactions (2PC) are not available across our services.

## Options
1. Choreography (each service reacts to events)
2. Orchestration (a checkout-orchestrator drives the steps)
3. Put everything in one service

## Decision
Option 2. One place to see the state of every checkout; explicit compensations.

## Consequences
+ Easy to debug and reason about; timeouts in one place
− One more service; orchestrator must be highly available
```

## Starter ADRs to write on Day 10

1. Microservices in a monorepo
2. Java + Spring Boot 4 for the backend
3. PostgreSQL, one database per service
4. Kafka for events + transactional outbox
5. Orchestrated saga for checkout
6. Keycloak (OIDC) for identity
7. Flutter for mobile, Angular for web
8. Money as integer paise
