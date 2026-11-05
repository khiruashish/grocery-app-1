# Import the Backlog

<div class="gp-banner" markdown>
Two ways to put the whole playbook into Jira on Day 1: **(A) CSV import** in the Jira UI (no code), or **(B) the API
script** (good for re-running and partial imports). Both use the same generated file.
</div>

[:material-download: Download grocery-jira-import.csv](../assets/jira/grocery-jira-import.csv){ .md-button .md-button--primary }

**Contents:** 33 epics · 209 stories · 251 sub-tasks = **493 issues**. Columns: `Issue Id`, `Parent Id`, `Issue Type`,
`Summary`, `Description` (Jira wiki markup), `Priority`, and `Labels` (repeated columns).

## Option A: CSV import in Jira (5 minutes)

1. In Jira, open the **GRO** project → top-right **⋯** → **Import work items** (or **Settings → System →
   External system import → CSV**, depending on your Jira version).
2. Upload `grocery-jira-import.csv`. Encoding: **UTF-8**. Delimiter: **,**
3. Map the columns:

    | CSV column | Jira field |
    |---|---|
    | Issue Id | **Issue Id** (or "Work item Id") |
    | Parent Id | **Parent Id** (or "Parent") |
    | Issue Type | Issue Type |
    | Summary | Summary |
    | Description | Description |
    | Priority | Priority |
    | Labels | Labels |

4. Map the values if Jira asks. In a **team-managed** project, map `Sub-task` → `Subtask`.
5. Run the import, then check: **Backlog** shows 209 stories under 33 epics.

!!! tip "Import in two passes if parents don't link"
    Some Jira versions link parents only when the parent is created first in the same file (the CSV is already
    ordered that way). If sub-tasks still don't attach, import twice: first a copy of the file with only the
    Epic + Story rows, then a copy with only the Sub-task rows.

## Option B: create issues with the API script

Uses only the Python standard library. It reads the project's real issue type names, sets parents correctly, and
keeps a state file so a re-run never creates duplicates.

1. Create an API token at **id.atlassian.com → Security → API tokens**.
2. Run it:

```bash
export JIRA_BASE_URL=https://<your-site>.atlassian.net
export JIRA_EMAIL=you@example.com
export JIRA_API_TOKEN=<token>
```

```bash title="preview"
python3 tools/jira_create.py --project GRO --dry-run
```

```bash title="Day 1: just Phase 1 (27 issues)"
python3 tools/jira_create.py --project GRO --only-phase 1
```

```bash title="everything (≈ 493 issues, a few minutes)"
python3 tools/jira_create.py --project GRO
```

!!! warning "Keep the token secret"
    Never commit it or paste it into a document. `tools/.jira-created.json` (the state file) is in `.gitignore`.

## Changing the plan later

The CSV is **generated from this playbook**, so edit the Markdown, not the CSV:

1. Change a day in `docs/plan/…`, a feature in `docs/blueprint/functionality.md`, or a week in the growth table.
2. Regenerate:

```bash
python3 tools/build_jira_csv.py
```

3. The API script creates only the **new** issues (new ids). For changed issues, edit them in Jira directly.

## Prefer to have Claude create the tickets?

If you connect the **Atlassian (Jira) connector** to Claude in your claude.ai settings, Claude can create and
update these issues for you directly, e.g. "create Sprint 3's stories in GRO".
