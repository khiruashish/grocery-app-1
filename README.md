# Grocery App — Build Playbook

A **day-by-day playbook** for building a Flipkart / BigBasket-style grocery marketplace:

- **Backend:** Java 25 LTS (21 also works) · Spring Boot 4 · microservices · PostgreSQL · Kafka · Redis
- **Web:** Angular (customer web + admin console)
- **Mobile:** Flutter (customer app + rider app, Android & iOS)

Built with [MkDocs Material](https://squidfunk.github.io/mkdocs-material/) and a custom 3D theme layer.

## What's inside

| Section | Content |
|---|---|
| **Start Here** | What to do first (features → design → database → code), how many microservices (12 for the MVP, ~26 at full scale), tech stack |
| **Blueprint** | Functionality catalog, system design diagrams, database design, API & event design |
| **Day-by-Day Plan** | 100 working days in 10 phases, with a "done when" check for each day, plus a growth roadmap |
| **Templates** | Daily log, feature spec, ADR, new-service checklist |
| **Reference** | Git workflow, glossary |

## Run it locally

```bash
pip install -r requirements.txt
mkdocs serve          # http://127.0.0.1:8000
mkdocs build --strict # static site in ./site
```
