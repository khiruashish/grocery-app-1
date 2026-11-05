# Solution · Phase 10 · Launch (Days 93–100)

<div class="gp-banner" markdown>
Harden, measure, provision, and go live, **small**. Every step here has a checklist you can tick in Jira.
</div>

## Day 93 · Security review

**Features:** `CUS-014`, `ADM-017`, `PLT-015`

```bash
./gradlew dependencyCheckAnalyze          # org.owasp.dependencycheck plugin
```

```bash
trivy image grocery/order-service:latest --severity HIGH,CRITICAL --exit-code 1
```

```bash
gitleaks detect --source . --redact
```

```java title="IDOR test for every 'own data' endpoint"
@Test void cannotReadOthersOrder() throws Exception {
    var order = givenOrderOf(USER_A);
    mvc.perform(get("/api/v1/orders/" + order).with(jwtFor(USER_B))).andExpect(status().isNotFound());
}
```

```java title="audit log (ADM-017): one aspect for all admin endpoints"
@Aspect @Component
class AdminAudit {
    private final AuditRepository audit;
    AdminAudit(AuditRepository audit) { this.audit = audit; }
    @AfterReturning("@annotation(org.springframework.security.access.prepost.PreAuthorize) && within(com.grocery..api..Admin*)")
    void log(JoinPoint jp) { audit.save(AuditEntry.of(currentUser(), jp.getSignature().toShortString(), argsSummary(jp))); }
}
```

DPDP (CUS-014, PLT-015): `DELETE /users/me` anonymises the PII (name, phone, addresses), keeps invoices (they're legally
required), and publishes `identity.user.deleted` so other services purge their copies. Encrypt RDS/S3 at rest with KMS.

!!! success "Verify"
    Zero HIGH or CRITICAL findings open, and the IDOR test exists for every `/me` and `{id}` endpoint.

## Day 94 · Load testing

**Features:** platform / enabling work (no catalog feature)

```javascript title="load/browse-and-checkout.js (k6)"
import http from 'k6/http';
import { check, sleep } from 'k6';
export const options = {
  scenarios: {
    browse:   { executor: 'constant-arrival-rate', rate: 100, timeUnit: '1s', duration: '10m', preAllocatedVUs: 200, exec: 'browse' },
    checkout: { executor: 'constant-arrival-rate', rate: 2,   timeUnit: '1s', duration: '10m', preAllocatedVUs: 50,  exec: 'checkout' },
  },
  thresholds: { 'http_req_duration{scenario:browse}': ['p(95)<300'], 'http_req_failed': ['rate<0.01'] },
};
export function browse() {
  const r = http.get(`${__ENV.BASE}/api/v1/products?categoryId=${__ENV.CAT}&storeId=${__ENV.STORE}`);
  check(r, { ok: (x) => x.status === 200 }); sleep(1);
}
export function checkout() { /* login (pre-generated tokens), add to cart, POST /checkouts with COD */ }
```

```bash
k6 run -e BASE=https://staging.api.example.in -e CAT=... -e STORE=... load/browse-and-checkout.js
```

Common fixes: a missing index (`EXPLAIN ANALYZE`), HikariCP pool size (start at 10–20 per pod), N+1 JPA queries (`@EntityGraph`), and Redis caching for hot reads.

!!! success "Verify"
    The k6 thresholds pass at 3× the expected peak.

## Day 95 · Observability & alerts

**Features:** `PLT-007`

```yaml title="prometheus alert rules"
groups:
- name: grocery
  rules:
  - alert: CheckoutSuccessLow
    expr: sum(rate(checkout_completed_total[10m])) / sum(rate(checkout_started_total[10m])) < 0.95
    for: 10m
    labels: { severity: page }
  - alert: HighErrorRate
    expr: sum(rate(http_server_requests_seconds_count{status=~"5.."}[5m])) by (service) / sum(rate(http_server_requests_seconds_count[5m])) by (service) > 0.01
    for: 5m
  - alert: DeadLetterNotEmpty
    expr: sum(kafka_topic_partition_current_offset{topic=~".*\\.DLT"}) > 0
```

```java title="business metric"
meterRegistry.counter("checkout_started_total").increment();
```

```dart title="product analytics (PLT-007)"
await FirebaseAnalytics.instance.logAddToCart(items: [AnalyticsEventItem(itemId: sku.id, itemName: sku.name, price: sku.pricePaise / 100, quantity: 1)], currency: 'INR');
```

Runbooks in `docs/runbooks/`: payment gateway down, Kafka consumer lag, DB failover, SMS provider down.

!!! success "Verify"
    Stop the payment service in staging: the alert fires within 5 minutes, and the runbook explains what to do.

## Day 96 · Cloud infrastructure

**Features:** platform / enabling work (no catalog feature)

```hcl title="infra/terraform/environments/prod/main.tf (excerpt)"
module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  name    = "grocery-prod"
  cidr    = "10.0.0.0/16"
  azs     = ["ap-south-1a", "ap-south-1b", "ap-south-1c"]     # Mumbai: low latency + data in India
  private_subnets = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
  public_subnets  = ["10.0.101.0/24", "10.0.102.0/24", "10.0.103.0/24"]
  enable_nat_gateway = true
  single_nat_gateway = true                                   # cheaper at launch
}
module "eks" { source = "terraform-aws-modules/eks/aws" ... }
resource "aws_budgets_budget" "monthly" { budget_type = "COST" limit_amount = "500" limit_unit = "USD" time_unit = "MONTHLY" ... }
```

```bash
terraform init && terraform plan -out plan.tfplan      # review carefully: apply costs real money
```

Cost-saving start: one RDS instance with a database per service, a small MSK cluster (or a Redpanda/Kafka pod at first),
spot nodes for stateless services, and a single NAT gateway.

!!! success "Verify"
    `terraform plan` has been reviewed by a second person, the budget alert is set, and staging is up.

## Day 97 · Staging deploy & full E2E

**Features:** `PLT-014`

```yaml title="infra/argocd/apps/order-service.yaml"
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata: { name: order-service, namespace: argocd }
spec:
  project: default
  source: { repoURL: https://github.com/<you>/grocery-app, path: infra/helm/order-service, targetRevision: main,
            helm: { valueFiles: [values-staging.yaml] } }
  destination: { server: https://kubernetes.default.svc, namespace: grocery }
  syncPolicy: { automated: { prune: true, selfHeal: true } }
```

Restore drill (PLT-014): restore last night's RDS snapshot into a new instance, point a test stack at it, and run the E2E suite.

!!! success "Verify"
    Every E2E suite (API, Playwright, Flutter integration) is green on staging, and the restore drill took less than your target RTO.

## Day 98 · Real data & operations

**Features:** `PLT-016`

- Load the real catalog with the Day 78 CSV importer. Photograph products on a white background (1:1, ≥ 1000 px).
- Payment gateway **live KYC** (business PAN, GST, bank, website with legal pages). SMS **DLT** templates approved.
- Legal pages (PLT-016): Terms, Privacy, Refund & Cancellation, Shipping, and the **Grievance Officer** name and contact (required by the IT Rules / Consumer Protection (E-Commerce) Rules).
- Show seller details and the FSSAI licence number in the app footer and on invoices.

!!! success "Verify"
    A real ₹1 test product ordered in production is delivered and refunded.

## Day 99 · Beta / UAT

**Features:** platform / enabling work (no catalog feature)

```markdown title="docs/beta/feedback-form.md"
1. How easy was it to find what you wanted? (1–5)
2. Was anything confusing at checkout?
3. Was the delivery on time? Items fresh and correct?
4. What one thing would make you order again?
```

Run a "war room" for the day: dashboards on a screen, one person on support WhatsApp, one on ops, and one fixing bugs.
Log every issue in Jira with the label `beta`.

!!! success "Verify"
    10 consecutive real orders are delivered with no manual database fixes.

## Day 100 · Go-live

**Features:** platform / enabling work (no catalog feature)

- [ ] Backups are automated and the restore has been tested
- [ ] Alerts route to an on-call phone, and the runbooks are linked from the alerts
- [ ] Rollback plan: ArgoCD rollback to the previous image, and Flyway migrations are backward-compatible
- [ ] Feature flags let you turn off risky features without a deploy
- [ ] Support phone and WhatsApp are staffed; riders and store staff are briefed
- [ ] Play Store: promote internal → production (staged rollout 20%). App Store: submit for review → release
- [ ] Launch announcement in the target pincodes (society WhatsApp groups, flyers, first-order coupon)

!!! success "Verify"
    🚀 Real customers are ordering. Next: [growth weeks](phase-11-growth.md).
