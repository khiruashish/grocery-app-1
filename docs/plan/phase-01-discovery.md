# Phase 1 · Discovery (Days 1–5)

<div class="gp-banner" markdown>
**Goal:** know *what* you're building before you decide *how*. **Output:** a vision document, a
[functionality catalog](../blueprint/functionality.md), an MVP scope, and a backlog. **No code yet.**
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>1</span>

### Vision, business model & competitor study
- Write a **one-page vision**: who it's for, which city, and what makes it different (speed? price?
  organic?).
- Pick the **business model**: *inventory* (you own the stock, like BigBasket) or *marketplace* (sellers
  own it, like Flipkart). **Recommendation:** start inventory-led and add the marketplace later.
- Pick the **delivery model**: scheduled slots, instant (10–30 min from dark stores), or both.
- Install BigBasket, Blinkit, Zepto, and Flipkart Minutes. Screenshot every screen of the journey and
  list what you like and dislike.
- Create the GitHub repo, add this playbook, and set up SSH keys.
- Create the **Jira project** (see [Jira from Day 1](../jira/index.md)) and import the starter backlog CSV.

<div class="gp-done" markdown>**Done when:** `docs/vision.md` is committed and you can explain the
business in two sentences.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>2</span>

### Personas & the customer journey
- Write the 6 [personas](../blueprint/functionality.md#personas): customer, seller, rider, ops, admin,
  support.
- Map the **customer journey**: install → locate → browse → search → cart → checkout → pay → track →
  receive → rate → reorder.
- List every customer feature under each journey step.

<div class="gp-done" markdown>**Done when:** the customer section of the functionality catalog is
complete.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>3</span>

### Seller, rider, ops & admin features
- Map the rider journey: online → assigned → pick up → navigate → OTP → delivered → earnings.
- Map the ops journey: receive stock → order queue → pick → pack → hand over.
- Map the admin features: catalog, pricing, zones and slots, refunds, reports.
- Write down **business rules** as you find them: max quantity per order, minimum order value, delivery
  fee threshold, cancellation window.

<div class="gp-done" markdown>**Done when:** every persona has a feature list and `docs/business-rules.md`
exists.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>4</span>

### MVP scope & non-functional requirements
- Tag every feature **MVP / Later** (MoSCoW). Be ruthless: if launch day works without it, it's Later.
- Write the [non-functional requirements](../blueprint/functionality.md#non-functional-requirements-day-4):
  scale, latency, availability, security, compliance.
- Estimate data volumes: SKUs, orders/day, peak orders/minute (6–9 pm), images.

<div class="gp-done" markdown>**Done when:** the MVP list fits on one page and the NFR table has
numbers, not adjectives.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>5</span>

### Backlog, wireframes & review 📋
- Turn every MVP feature into **user stories** using the [feature spec template](../toolkit/feature-spec.md).
- Put them in **Jira** (Scrum board, 2-week sprints) with columns To Do → In Progress → In Review → Done.
- Each story references a feature ID from the catalog (e.g. `CUS-002`).
- Draw low-fidelity **wireframes** of the 10 key screens (home, category, product, search, cart,
  checkout, payment, order tracking, rider task, admin product form), in Figma or on paper.
- **Review:** read everything once more and cut anything you aren't sure about.

<div class="gp-done" markdown>**Done when:** 📋 **scope is frozen**, the Jira backlog has every MVP story, and the
wireframes are in the repo.</div>
</div>
