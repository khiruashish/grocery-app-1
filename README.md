# Grocery App — Build Playbook

A **day-by-day playbook** for building a Flipkart / BigBasket-style grocery marketplace:

- **Backend:** Java 25 LTS (21 also works) · Spring Boot 4 · microservices · PostgreSQL · Kafka · Redis
- **Web:** Angular (customer web + admin console)
- **Mobile:** Flutter (customer app + rider app, Android & iOS)

Built with [MkDocs Material](https://squidfunk.github.io/mkdocs-material/) and a custom 3D theme layer.

## What's inside

| Section | Content |
|---|---|
| **How It Works** | How grocery and e-commerce platforms (BigBasket, Flipkart, Amazon) work, from the fundamentals, following one example order |
| **Start Here** | What to do first (features → design → database → code), how many microservices (12 for the MVP, ~26 at full scale), tech stack |
| **Blueprint** | Functionality catalog (225 features), system design diagrams, database design, API & event design |
| **Day-by-Day Plan** | 100 working days in 10 phases, with a "done when" check for each day, plus a growth roadmap |
| **Solution** | How to implement each of the 100 days: steps, commands, starter code, and verify checks |
| **All 26 Services** | Every service after launch (15 new services, 3 BFFs, 7 growth themes): features with acceptance criteria, data model, API, events, step-by-step build, and a generated Jira backlog (482 issues) |
| **Jira** | Jira from Day 1: setup, structure, workflow, and a generated backlog (493 issues) |
| **Templates** | Daily log, feature spec, ADR, new-service checklist |
| **Reference** | Git workflow, glossary |

## Run it locally

```bash
pip install -r requirements.txt
mkdocs serve          # http://127.0.0.1:8000
mkdocs build --strict # static site in ./site
```

## Jira backlog

```bash
python3 tools/build_jira_csv.py                      # regenerate docs/assets/jira/grocery-jira-import.csv
python3 tools/jira_create.py --project GRO --dry-run # or create the issues via the Jira REST API
python3 tools/build_services_jira_csv.py             # backlog for the All 26 Services tab (after the line above)
```

The live site is https://khiruashish.github.io/grocery-app-1/ (redeployed by `.github/workflows/docs.yml` on every push).
