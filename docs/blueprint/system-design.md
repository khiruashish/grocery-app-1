# System Design

<div class="gp-banner" markdown>
The output of **Days 6–10**: diagrams you can show anyone, from an investor to a new developer. They
are written in **Mermaid**, so they live in Git next to the code and change in the same PRs.
</div>

## 1. Context diagram (C4 level 1)

Who uses the system, and which outside systems it depends on.

```mermaid
flowchart LR
  C((Customer)) --> SYS[Grocery Platform]
  R((Rider)) --> SYS
  O((Ops / Admin)) --> SYS
  SYS --> PG[Payment gateway<br/>Razorpay/Cashfree]
  SYS --> SMS[SMS / OTP provider]
  SYS --> FCM[Firebase push]
  SYS --> MAP[Maps API]
```

## 2. Container diagram (C4 level 2)

```mermaid
flowchart TB
  subgraph Apps
    FA[Flutter customer app]
    FR[Flutter rider app]
    AW[Angular customer web]
    AD[Angular admin console]
  end
  Apps --> CDN[CDN + WAF] --> GW[API gateway<br/>Spring Cloud Gateway]
  GW --> KC[Keycloak / Cognito]
  GW --> SVC

  subgraph SVC[Spring Boot microservices]
    ID[identity] --- CAT[catalog] --- SV[serviceability] --- PR[pricing]
    INV[inventory] --- CART[cart] --- CO[checkout-orchestrator] --- ORD[order]
    PAY[payment] --- DEL[delivery] --- NOT[notification]
  end

  SVC --> PGDB[(PostgreSQL<br/>one DB per service)]
  SVC --> RD[(Redis)]
  SVC <--> K{{Kafka}}
  K --> OS[(OpenSearch)]
  CAT --> S3[(S3 images)]
```

## 3. Sync vs async: the rule

| Use **synchronous REST** when… | Use **Kafka events** when… |
|---|---|
| The caller needs the answer *now* (price this cart) | Other services just need to *know* (order placed) |
| A step in the checkout saga | Updating read models (search index, analytics) |
| Reading data owned by another service | Sending notifications |

## 4. Checkout saga (the hardest flow)

Checkout touches four services. If any step fails, the steps before it are **compensated** (undone).

```mermaid
sequenceDiagram
  autonumber
  participant App
  participant CO as checkout-orchestrator
  participant INV as inventory
  participant SV as serviceability
  participant PR as pricing
  participant PAY as payment
  participant ORD as order
  App->>CO: POST /checkouts (Idempotency-Key)
  CO->>INV: reserve(items, store) — TTL 15 min (backstop)
  INV-->>CO: reservationId
  CO->>SV: reserveSlot(slot, store)
  SV-->>CO: slot booked
  CO->>PR: finalize(cart, address)
  PR-->>CO: total ₹ (in paise)
  CO->>PAY: createIntent(total)
  PAY-->>App: UPI / card payment page
  App->>PAY: pays
  PAY-->>CO: payment.succeeded (webhook → event)
  CO->>ORD: createOrder(...) → PLACED
  ORD-->>CO: orderId
  CO->>INV: confirm reservation (stock is now sold)
  CO->>ORD: confirm → CONFIRMED
  Note over CO: no payment within 10 min → time out.<br/>On any failure → release stock and slot,<br/>refund payment, mark checkout FAILED
```

## 5. Order state machine

```mermaid
stateDiagram-v2
  [*] --> PLACED
  PLACED --> CONFIRMED: checkout confirmed the stock
  PLACED --> CANCELLED: checkout compensation
  CONFIRMED --> PACKING
  PACKING --> READY_FOR_PICKUP
  READY_FOR_PICKUP --> OUT_FOR_DELIVERY: rider picked up
  OUT_FOR_DELIVERY --> DELIVERED: OTP verified
  OUT_FOR_DELIVERY --> UNDELIVERED: customer unavailable
  CONFIRMED --> CANCELLED: customer cancels
  PACKING --> CANCELLED: out of stock
  DELIVERED --> [*]
  CANCELLED --> [*]
```

An order only exists once payment has succeeded (or COD was chosen). A failed or abandoned payment never
creates an order: it fails the **checkout**, not the order. `PLACED` is the short moment between the saga's
`CREATE_ORDER` and `CONFIRM` steps; store staff work from `CONFIRMED` onward.

## 6. Inside every service: hexagonal layers

```mermaid
flowchart LR
  API[api<br/>REST controllers, DTOs] --> APP[application<br/>use cases, @Transactional]
  APP --> DOM[domain<br/>entities, rules, ports]
  INF[infrastructure<br/>JPA, Kafka, HTTP clients] --> DOM
```

The `domain` layer has **no Spring imports**, so business rules can be unit-tested in milliseconds.
ArchUnit tests enforce the dependency direction.

## 7. Deployment (cloud)

```mermaid
flowchart TB
  U[Users] --> CF[CloudFront + WAF]
  CF --> ALB[Load balancer]
  ALB --> EKS[EKS cluster<br/>one Deployment per service, HPA]
  EKS --> RDS[(RDS PostgreSQL)]
  EKS --> EC[(ElastiCache Redis)]
  EKS --> MSK{{MSK Kafka}}
  EKS --> AOS[(OpenSearch)]
  GH[GitHub Actions] --> ECR[ECR images] --> ARGO[ArgoCD] --> EKS
```

!!! tip "Write down every decision as an ADR"
    Every choice above (Kafka over RabbitMQ, PostGIS for zones, saga over 2PC) gets a one-page
    [Architecture Decision Record](../toolkit/adr.md). In six months you'll be glad you know *why*.
