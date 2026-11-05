# Git Workflow

<div class="gp-banner" markdown>
**Trunk-based development:** `main` is always deployable. Every story is a short-lived branch, then a PR,
then CI goes green, then you squash-merge. Branches should live hours or days, not weeks.
</div>

## Branch names

| Type | Example |
|---|---|
| Feature | `feat/inventory-reservations` |
| Fix | `fix/cart-total-rounding` |
| Docs | `docs/adr-saga` |
| Chore | `chore/upgrade-spring-boot` |

## Commit messages ([Conventional Commits](https://www.conventionalcommits.org/))

```text
feat(inventory): reserve stock with row locks and TTL
fix(pricing): round GST per line, not per order
docs(adr): 0005 orchestrated checkout saga
```

## Every day

```bash
git switch main && git pull
```

```bash
git switch -c feat/inventory-reservations
```

```bash
git add -A && git commit -m "feat(inventory): reserve stock with row locks"
```

```bash
git push -u origin feat/inventory-reservations
```

Then open a PR on GitHub, wait for CI to go green, review your own diff, and squash-merge.

## Run this playbook locally

```bash
pip install -r requirements.txt
```

```bash
mkdocs serve
```

Open <http://127.0.0.1:8000>. To build a static site into `site/`:

```bash
mkdocs build --strict
```
