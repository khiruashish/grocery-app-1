# Week 25 · support-service

<div class="gp-banner" markdown>
**Help when something goes wrong.** A help centre for common questions, chat and tickets linked to orders,
call-backs, and masked calls between customer and rider, with agents who can refund within limits.
</div>

| | |
|---|---|
| **Type** | New domain service |
| **Service** | `support-service` |
| **Build** | Week 25 |
| **Owns** | FAQ articles, tickets, chat conversations, call-back requests, masked-call sessions |
| **Database** | PostgreSQL `support` |
| **Depends on** | order (order context), returns (claims), delivery (rider phone), a masked-calling provider |
| **Jira epic** | `SVC-support` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| CUS-132 | Help centre / FAQ | Given the help screen, when a customer searches "refund", then matching articles appear, and articles can be updated from the console without an app release |
| CUS-133 | In-app support chat | Given a logged-in customer, when they start a chat, then an agent sees their recent orders next to the conversation, and messages are delivered in real time |
| CUS-134 | Raise a ticket linked to an order | Given an order, when the customer raises a ticket, then it has the order id, a category, and an SLA due time, and the customer is notified on every status change |
| CUS-135 | Request a call-back | Given support hours, when a customer requests a call-back, then it is queued with a time slot and assigned to an agent |
| CUS-113 | Call / chat the rider through a masked number | Given an order out for delivery, when the customer taps "Call rider", then the call connects through a virtual number and neither side sees the other's real number |

## Data model

```sql title="support: V1__init.sql"
CREATE TABLE faq_article (id UUID PRIMARY KEY, slug TEXT UNIQUE NOT NULL, title TEXT NOT NULL, body_md TEXT NOT NULL,
  category TEXT NOT NULL, locale TEXT NOT NULL DEFAULT 'en', published BOOLEAN NOT NULL DEFAULT false);
CREATE TABLE ticket (id UUID PRIMARY KEY, number TEXT UNIQUE NOT NULL, user_id UUID NOT NULL, order_id UUID,
  category TEXT NOT NULL, status TEXT NOT NULL,      -- OPEN, PENDING_CUSTOMER, RESOLVED, CLOSED
  priority TEXT NOT NULL, assignee UUID, sla_due_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(), updated_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE message (id UUID PRIMARY KEY, ticket_id UUID REFERENCES ticket(id), author_type TEXT NOT NULL,
  author_id UUID, body TEXT NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE callback_request (id UUID PRIMARY KEY, user_id UUID NOT NULL, ticket_id UUID, slot_start TIMESTAMPTZ NOT NULL, status TEXT NOT NULL);
CREATE TABLE masked_session (order_id UUID PRIMARY KEY, virtual_number TEXT NOT NULL, expires_at TIMESTAMPTZ NOT NULL);
```

## API

| Method & path | Caller | Purpose |
|---|---|---|
| `GET /api/v1/help/articles?q=` | apps | Search the help centre |
| `POST /api/v1/tickets` · `GET /api/v1/tickets/{id}` | apps | Raise and follow tickets |
| WebSocket `/support/chat/{ticketId}` | apps, console | Live chat |
| `POST /api/v1/callbacks` | apps | Request a call-back |
| `POST /api/v1/orders/{id}/call-rider` | customer app | Start a masked call |
| `GET /api/v1/admin/tickets` · actions | console | Agent queue, assign, reply, refund within limit |

## Events

| Direction | Event | Why |
|---|---|---|
| Publishes | `support.ticket.status-changed` | Notification tells the customer |
| Consumes | `order.order.status-changed` | Close the masked-call session after delivery |
| Consumes | `returns.return.approved` | Link the refund to the ticket |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### Schema & help centre
- Migration above; FAQ articles in Markdown with categories and locales; full-text search with PostgreSQL `tsvector`.
- Console editor to publish articles.

**Features:** CUS-132

<div class="gp-done" markdown>**Done when:** an article published in the console appears in the app search within a minute.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Tickets with SLAs
- Ticket numbers like `T-2612-000031`; SLA due time by category and priority; auto-escalate when overdue.
- Agent actions: reply, change status, refund up to ₹1,000 without approval (through returns/ledger).

**Features:** CUS-134

<div class="gp-done" markdown>**Done when:** an overdue ticket is escalated automatically and the customer is notified of each status change.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Chat & call-backs
- WebSocket chat stored as ticket messages; agent view shows the customer's last 5 orders.
- Call-back requests with time slots and assignment.

**Features:** CUS-133, CUS-135

<div class="gp-done" markdown>**Done when:** a chat message reaches the agent in under a second on staging, and a call-back appears in the agent's queue for its slot.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Masked calling
- Integrate a masked-calling provider: allocate a virtual number per order, bridge customer ↔ rider, expire it on delivery.
- Chat with the rider through the same session.

**Features:** CUS-113

<div class="gp-done" markdown>**Done when:** a test call connects through the virtual number and the number stops working after delivery.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Screens & release
- Flutter help, ticket and chat screens; "Call rider" button; Angular agent console.
- Release behind the `support` flag; agent training on refund limits.

<div class="gp-done" markdown>**Done when:** an agent resolves a test ticket with a refund, end to end on staging.</div>
</div>

## Key code

```java title="application/AgentRefund.java"
if (amountPaise > agent.refundLimitPaise())          // ₹1,000 for agents; supervisors higher
    return approvals.request(ticketId, agent.id(), amountPaise);
returns.approveClaim(ticket.orderId(), lines, RefundTo.WALLET, "SUPPORT:" + agent.id());
```

## Jira

Epic `SVC-support` · one story per feature · stories `SVC-support-T1` … `T5` with sub-tasks. Labels:
`growth`, `svc-support`, `week-25`, `sprint-13`.
