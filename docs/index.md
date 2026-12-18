---
hide:
  - navigation
  - toc
---

<div class="gp-hero" markdown>
<div markdown>

# Grocery App Build Playbook

A day-by-day plan for building a **Flipkart / BigBasket-style grocery marketplace**: a **Spring Boot**
microservice backend, an **Angular** web app, and **Flutter** apps for **Android and iOS**.

If you don't know where to start, start on Day 1. Each day lists the work and the result that means
the day is finished.

[Where do I start?](start/what-to-do-first.md){ .md-button .md-button--primary }
[Open Day 1](plan/phase-01-discovery.md){ .md-button }

</div>
<div class="gp-scene" aria-hidden="true"><div class="gp-cube">
<span>Discover</span><span>Design</span><span>Data</span><span>Build</span><span>Test</span><span>Launch</span>
</div></div>
</div>

## The short answer

!!! tip "Do it in this order: features → design → database → code"
    1. **Find all the functionality first** (Days 1–5). Until you know what the app must do, you can't
       draw the system or design tables.
    2. **Then draw the system design** (Days 6–10). The features tell you where the service boundaries
       go.
    3. **Then design the database** (Days 11–15). Each service owns its own database, so you can only
       design tables once you know which service owns which data.
    4. **Then write code** (Day 16 onward). Shared foundations come first, then the services one by one,
       then the web and mobile apps.

    **Microservices:** launch with **12** (the MVP) and grow to **about 26** as the business grows.
    [See the full list →](start/how-many-microservices.md)

## The 100-day journey

<div class="gp-timeline">
<a href="plan/phase-01-discovery/"><b>Days 1–5</b>Discovery</a>
<a href="plan/phase-02-system-design/"><b>Days 6–10</b>System design</a>
<a href="plan/phase-03-database-api/"><b>Days 11–15</b>Database & API</a>
<a href="plan/phase-04-foundations/"><b>Days 16–25</b>Foundations</a>
<a href="plan/phase-05-core-services/"><b>Days 26–45</b>Core services</a>
<a href="plan/phase-06-checkout-orders/"><b>Days 46–60</b>Checkout & orders</a>
<a href="plan/phase-07-delivery-search/"><b>Days 61–70</b>Delivery & search</a>
<a href="plan/phase-08-angular-web/"><b>Days 71–80</b>Angular web</a>
<a href="plan/phase-09-flutter-mobile/"><b>Days 81–92</b>Flutter mobile</a>
<a href="plan/phase-10-launch/"><b>Days 93–100</b>Launch 🚀</a>
</div>

## What's inside

<div class="grid cards" markdown>

-   :material-lightbulb-on-outline:{ .lg .middle } __How It Works__

    ---

    New to e-commerce? How BigBasket, Flipkart, and Amazon work from the ground up: business models,
    the life of an order, inventory, pricing and GST, payments, delivery, sellers, and sale days.

    [:octicons-arrow-right-24: Learn the basics](how-it-works/index.md)

-   :material-compass-outline:{ .lg .middle } __Start Here__

    ---

    What to do first, how many microservices you need, and which tech stack and tools to use.

    [:octicons-arrow-right-24: Start](start/index.md)

-   :material-floor-plan:{ .lg .middle } __Blueprint__

    ---

    All 225 features (customer, seller, rider, ops, admin, finance, platform), system design diagrams,
    database design, and API and event conventions.

    [:octicons-arrow-right-24: Blueprint](blueprint/index.md)

-   :material-calendar-check:{ .lg .middle } __Day-by-Day Plan__

    ---

    100 working days in 10 phases. Each day lists tasks and a "done when" check.

    [:octicons-arrow-right-24: Plan](plan/index.md)

-   :material-code-braces-box:{ .lg .middle } __Solution__

    ---

    How to build each day: steps, commands, starter code (Spring Boot, SQL, Angular, Flutter), and a
    check that it works.

    [:octicons-arrow-right-24: Solution](solution/index.md)

-   :material-hexagon-multiple-outline:{ .lg .middle } __All 26 Services__

    ---

    After launch: the 15 new services, 3 BFFs, and 7 growth themes, each with features and acceptance
    criteria, data model, API, events, step-by-step build, and its own Jira epic (482 issues).

    [:octicons-arrow-right-24: All services](services/index.md)

-   :material-jira:{ .lg .middle } __Jira from Day 1__

    ---

    A ready backlog with 493 issues (epics, stories, sub-tasks) for all 100 days and all 225 features. Import it
    by CSV or with a script.

    [:octicons-arrow-right-24: Jira](jira/index.md)

-   :material-file-document-edit-outline:{ .lg .middle } __Templates__

    ---

    Copy-paste templates for the daily log, feature spec, ADR, and new-service checklist.

    [:octicons-arrow-right-24: Templates](toolkit/index.md)

</div>

## Who this is for

<div class="grid cards" markdown>

-   :material-account:{ .lg .middle } __Solo developer__

    ---

    Follow the days in order. One day is about 6–8 focused hours. Expect about 5 months to an MVP
    launch.

-   :material-account-group:{ .lg .middle } __Small team (3–5)__

    ---

    Phases 1–4 run together. After that, backend, web, and mobile run **in parallel**, which brings the
    MVP to about 10–12 weeks.

</div>
