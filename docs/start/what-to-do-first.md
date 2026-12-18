# What to Do First

<div class="gp-banner" markdown>
**The question:** do you start with the database, the system design diagram, or the list of features?
**The answer:** the list of features. Then the system design, then the database, then code.
</div>

## The correct order

<div class="gp-stack" markdown>
<div>1 · Functionality <span>— what must the app do, for whom? (Days 1–5)</span></div>
<div>2 · System design <span>— which services, how do they talk? (Days 6–10)</span></div>
<div>3 · Database & API <span>— which tables does each service own? (Days 11–15)</span></div>
<div>4 · Foundations <span>— repo, local stack, CI, shared libraries (Days 16–25)</span></div>
<div>5 · Services & apps <span>— build one vertical slice at a time (Days 26–92)</span></div>
<div>6 · Launch <span>— harden, load-test, release to the stores (Days 93–100)</span></div>
</div>

## Why not start with the database?

Starting with the database is the most common mistake. In a microservice system **each service owns its
own database**, and no service reads another service's tables. To design a table you have to know:

- **Which service owns it.** That comes from the system design.
- **Which features read and write it.** That comes from the functionality list.

If you design 80 tables first, you end up with one big shared database and a distributed monolith. Every
service is then coupled to every other service through the schema.

## Why not start with code?

Code written before the design gets rewritten. Five days of thinking now saves weeks later. You also need
the design to answer questions like:

- Can one order contain items from several sellers? *(Yes, so an order splits into shipments.)*
- When is stock taken: when the item goes into the cart, or at checkout? *(It's reserved at checkout and
  committed as soon as payment succeeds and the order is created.)*
- What happens if payment succeeds but the order can't be created? *(A saga with compensating steps.)*

## Then build in "vertical slices"

Once coding starts, don't build all the backend, then all the web, then all the mobile. Build **one
customer journey end to end** as early as you can, then widen it:

```mermaid
flowchart LR
  A[Browse products] --> B[Add to cart] --> C[Checkout & pay] --> D[Order placed] --> E[Delivered]
```

Your first milestone is **"I can place and pay for an order"** (Day 60). It proves that the hardest parts
of the system (inventory, pricing, payment, the checkout saga) work together.

## Common mistakes

!!! danger "Avoid these"
    - **Building 26 microservices on Day 1.** Start with the 12 the MVP needs.
    - **Using a shared database across services.** Use one database per service and reference other
      services' data by id only.
    - **Storing money as `double`.** Use `BIGINT` paise (₹1 = 100 paise).
    - **Publishing events straight from business code.** Use the transactional outbox pattern so an event
      can't be lost if the database commit fails.
    - **Leaving the mobile app until the end.** Start the Flutter skeleton by Day 81 at the latest; app
      store review takes time.
    - **Leaving tests for later.** Every day's "done when" includes tests.
