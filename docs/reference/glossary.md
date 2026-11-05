# Glossary

SKU
:   Stock Keeping Unit: one sellable variant, e.g. *Amul Taaza milk, 1 L pouch*.

Dark store
:   A small warehouse that isn't open to walk-in customers and only serves online orders for nearby
    pincodes. It makes 10–30 minute delivery possible.

Serviceability
:   Whether (and how) an address can be delivered to: which store, which modes, which slots.

MRP
:   Maximum Retail Price, printed on the pack in India. The selling price is ≤ MRP.

GST (CGST / SGST / IGST)
:   Indian Goods and Services Tax. Within one state it splits into central and state halves; between
    states it's IGST.

Paise
:   1/100 of a rupee. All money is stored as whole paise (`BIGINT`).

Bounded context
:   An area of the business with its own model and vocabulary. Usually one microservice.

Saga
:   A long business transaction made of local steps, each with a **compensation** that undoes it if a
    later step fails.

Transactional outbox
:   Write the event to an `outbox_event` table in the same DB transaction as the change; a relay
    publishes it to Kafka later. Events are never lost or sent for changes that rolled back.

Idempotency key
:   A unique client-generated key per action. Repeating the request returns the same result instead of
    doing the action twice.

BFF
:   Backend-for-frontend: an API layer tailored to one client (web, mobile, admin) that combines several
    service calls into one.

Hexagonal architecture
:   Also called ports & adapters. Business rules (domain) sit in the centre with no framework code;
    databases, HTTP, and Kafka are adapters around them.

C4 model
:   Four zoom levels of architecture diagrams: Context, Container, Component, Code.

ADR
:   Architecture Decision Record: a one-page note of a decision and why it was made.

FEFO
:   First-Expired-First-Out: pick the stock lot that expires soonest first. Important for dairy and
    produce.
