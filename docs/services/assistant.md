# Weeks 39–40 · assistant-service

<div class="gp-banner" markdown>
**An AI shopping assistant.** "Get me everything for paneer butter masala for 4" or "reorder my usual
monthly ration" becomes a cart. The assistant is a large language model with **tools**: it can search,
read past orders, and add to the cart, but it can **only add SKUs that search returned**, and the customer
always confirms.
</div>

| | |
|---|---|
| **Type** | New domain service |
| **Service** | `assistant-service` |
| **Build** | Weeks 39–40 |
| **Owns** | conversations, tool-call logs, safety settings, evaluation sets |
| **Database** | PostgreSQL `assistant` |
| **Depends on** | an LLM API with tool use (for example Claude through the Anthropic API), search, recipe, cart, order, support |
| **Jira epic** | `SVC-assistant` |

## Features

The catalog has no IDs for the assistant yet. These are **proposed** features (`NEW-AST-…`); add them to the
[functionality catalog](../blueprint/functionality.md) if you adopt them.

| ID | Feature | Acceptance criteria |
|---|---|---|
| NEW-AST-01 | Chat to build a cart | Given "ingredients for paneer butter masala for 4", when the customer sends it, then the assistant proposes in-stock items at their store with quantities and prices, and nothing is added until they tap "Add to cart" |
| NEW-AST-02 | Reorder "my usual" | Given a customer with past orders, when they ask for "my usual monthly ration", then the assistant proposes their most-repeated items in their usual quantities, marking anything out of stock |
| NEW-AST-03 | Order help | Given an order, when the customer asks "where is my order?" or "the milk was spoilt", then the assistant answers from the order's real status, or starts a claim through returns for the customer to confirm |
| NEW-AST-04 | Safe answers and hand-off | Given a question outside shopping, a medical or legal question, or an upset customer, when the assistant can't help safely, then it says so and offers a human agent through support |

## Data model

```sql title="assistant: V1__init.sql"
CREATE TABLE conversation (id UUID PRIMARY KEY, user_id UUID NOT NULL, store_id UUID NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(), closed_at TIMESTAMPTZ);
CREATE TABLE turn (id BIGSERIAL PRIMARY KEY, conversation_id UUID REFERENCES conversation(id), role TEXT NOT NULL,
  content JSONB NOT NULL, input_tokens INT, output_tokens INT, latency_ms INT, created_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE tool_call (id BIGSERIAL PRIMARY KEY, turn_id BIGINT REFERENCES turn(id), tool TEXT NOT NULL,
  input JSONB NOT NULL, output JSONB, error TEXT, latency_ms INT);
```

## API

| Method & path | Caller | Purpose |
|---|---|---|
| `POST /api/v1/assistant/conversations` | apps | Start a conversation (store id from serviceability) |
| `POST /api/v1/assistant/conversations/{id}/messages` (streamed) | apps | Send a message, stream the reply |
| `POST /api/v1/assistant/proposals/{id}/accept` | apps | Customer confirms; items go to the cart |

## Tools the model can call

| Tool | Calls | Guardrail |
|---|---|---|
| `search_products(query, filters)` | search-service | Only in-stock SKUs at the user's store |
| `get_recipe(name, serves)` | recipe-service | Returns category + quantity, then resolved SKUs |
| `get_past_orders(limit)` | order-service | Only the signed-in user's orders |
| `propose_cart(items)` | assistant (no side effect) | Every SKU must come from a search result in this conversation |
| `get_order_status(orderId)` | order-service | Only the user's own orders |
| `start_claim(orderId, lines, reason)` | returns-service | Creates a draft; the customer confirms |
| `handoff_to_human(summary)` | support-service | Creates a ticket with the conversation |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### Service, model client & tool loop
- Copy `service-template`; an LLM client behind an `AssistantModel` port; system prompt with the rules below.
- Tool loop: send the conversation and tool definitions, run the tools the model asks for, return results, repeat until it answers.
- Log every turn and tool call with tokens and latency.

<div class="gp-done" markdown>**Done when:** a scripted conversation calls `search_products` and returns an answer, with every call logged.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Build a cart from a request
- Tools: `search_products`, `get_recipe`, `propose_cart`; the server rejects any proposed SKU not returned by search in this conversation.
- Proposal card in the app; nothing reaches the cart until the customer taps "Add to cart".

**Features:** NEW-AST-01

<div class="gp-done" markdown>**Done when:** "paneer butter masala for 4" produces an in-stock proposal, and a made-up SKU id in a proposal is rejected by the server.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### "My usual" and order help
- `get_past_orders` and `get_order_status`, scoped to the signed-in user by the server (never by the model).
- `start_claim` creates a draft claim the customer confirms.

**Features:** NEW-AST-02, NEW-AST-03

<div class="gp-done" markdown>**Done when:** asking about another user's order id returns "not found", and a spoilt-milk complaint creates a draft claim.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Safety, hand-off & cost limits
- Refuse out-of-scope and unsafe requests politely; `handoff_to_human` to support with a summary.
- Limits: messages per user per day, max tool calls per turn, max tokens per conversation.

**Features:** NEW-AST-04

<div class="gp-done" markdown>**Done when:** a medical question gets a safe refusal with a hand-off offer, and a user over the daily limit is told so.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Evaluation set
- 100 real-style requests with expected outcomes (right items, no invented SKUs, correct refusals); run on every prompt or model change.
- Track cost per conversation and cart conversion.

<div class="gp-done" markdown>**Done when:** the evaluation set passes at the agreed threshold and runs in CI.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>6</span>

### Screens & release
- Flutter chat screen with streaming replies and proposal cards; release to 5% behind the `assistant` flag.

<div class="gp-done" markdown>**Done when:** the 5% cohort uses it for a week with no invented products and cost per conversation within budget.</div>
</div>

## Key code

```java title="application/ProposalGuard.java"
// The model proposes; the server decides. Only SKUs that search returned in THIS conversation are allowed.
void check(Conversation c, List<ProposedItem> items) {
    var seen = c.toolResults("search_products").flatMap(r -> r.skuIds().stream()).collect(toSet());
    var invented = items.stream().filter(i -> !seen.contains(i.skuId())).toList();
    if (!invented.isEmpty()) throw new DomainException("unknown-sku", 422, "Proposal contains items that were not found by search");
}
```

!!! tip "Rules for the system prompt"
    Only recommend products returned by `search_products`. Never state prices or stock from memory. Ask
    before adding anything to the cart. Use the customer's language. Hand off to a human for complaints you
    can't resolve, and for medical, legal, or financial advice.

## Jira

Epic `SVC-assistant` · one story per proposed feature · stories `SVC-assistant-T1` … `T6` with sub-tasks.
Labels: `growth`, `svc-assistant`, `week-39`, `sprint-20`.
