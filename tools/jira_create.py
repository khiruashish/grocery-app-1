#!/usr/bin/env python3
"""Create the playbook backlog directly in Jira Cloud via the REST API (alternative to CSV import).

  export JIRA_BASE_URL=https://<your-site>.atlassian.net
  export JIRA_EMAIL=you@example.com
  export JIRA_API_TOKEN=...        # https://id.atlassian.com/manage-profile/security/api-tokens
  python3 tools/jira_create.py --project GRO --dry-run          # show what would be created
  python3 tools/jira_create.py --project GRO --only-phase 1     # create Phase 1 only (Day 1 start)
  python3 tools/jira_create.py --project GRO                    # create everything
  python3 tools/jira_create.py --project GRO --csv docs/assets/jira/grocery-services-jira-import.csv \
      --only-epic SVC-promotion                                 # one guide from the All 26 Services tab

Creates Epics, then Stories (parent = epic), then Sub-tasks (parent = story). Issue type names are read from the
project, so it works for both company-managed ("Sub-task") and team-managed ("Subtask") projects. A state file
(tools/.jira-created.json) maps CSV ids to Jira keys, so re-running skips issues that already exist.
Only the Python standard library is used.
"""
import argparse
import base64
import csv
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSV_FILE = ROOT / "docs" / "assets" / "jira" / "grocery-jira-import.csv"
STATE = ROOT / "tools" / ".jira-created.json"


class Jira:
    def __init__(self, base, email, token):
        self.base = base.rstrip("/")
        self.auth = "Basic " + base64.b64encode(f"{email}:{token}".encode()).decode()

    def call(self, method, path, body=None):
        req = urllib.request.Request(self.base + path, method=method,
                                     data=None if body is None else json.dumps(body).encode(),
                                     headers={"Authorization": self.auth, "Accept": "application/json",
                                              "Content-Type": "application/json"})
        for attempt in range(5):
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    return json.loads(r.read() or b"{}")
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 4:                    # rate limited: back off and retry
                    time.sleep(int(e.headers.get("Retry-After", 2 ** attempt)))
                    continue
                raise SystemExit(f"{method} {path} -> {e.code}: {e.read().decode()[:500]}")


def load_rows(csv_file=CSV_FILE):
    with pathlib.Path(csv_file).open(encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        rows = []
        for r in reader:
            rec = dict(zip(header[:6], r[:6]))
            rec["Labels"] = [x for x in r[6:] if x]
            rows.append(rec)
        return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True, help="Jira project key, e.g. GRO")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only-phase", type=int, help="create only this MVP phase (1-10)")
    ap.add_argument("--skip-subtasks", action="store_true")
    ap.add_argument("--csv", default=str(CSV_FILE), help="CSV to load (default: the main backlog)")
    ap.add_argument("--only-epic", help="create only this epic and its stories and sub-tasks, e.g. SVC-promotion")
    a = ap.parse_args()

    rows = load_rows(a.csv)
    if a.only_epic:
        stories = {r["Issue Id"] for r in rows if r["Parent Id"] == a.only_epic}
        rows = [r for r in rows if r["Issue Id"] == a.only_epic or r["Parent Id"] == a.only_epic
                or r["Parent Id"] in stories]
    if a.only_phase:
        tag = f"phase-{a.only_phase:02d}"
        keep = {r["Issue Id"] for r in rows if tag in r["Labels"]}
        rows = [r for r in rows if r["Issue Id"] in keep or r["Parent Id"] in keep]
    if a.skip_subtasks:
        rows = [r for r in rows if r["Issue Type"] != "Sub-task"]
    order = {"Epic": 0, "Story": 1, "Sub-task": 2}
    rows.sort(key=lambda r: order[r["Issue Type"]])

    if a.dry_run:
        for r in rows:
            print(f"{r['Issue Type']:9} {r['Issue Id']:12} parent={r['Parent Id'] or '-':10} {r['Summary'][:80]}")
        print(f"\n{len(rows)} issues would be created in {a.project}")
        return

    missing = [v for v in ("JIRA_BASE_URL", "JIRA_EMAIL", "JIRA_API_TOKEN") if not os.environ.get(v)]
    if missing:
        sys.exit(f"set {', '.join(missing)} first (see the docstring)")
    jira = Jira(os.environ["JIRA_BASE_URL"], os.environ["JIRA_EMAIL"], os.environ["JIRA_API_TOKEN"])

    project = jira.call("GET", f"/rest/api/2/project/{a.project}")
    types = project.get("issueTypes", [])
    def pick(pred, label):
        for t in types:
            if pred(t):
                return t["name"]
        sys.exit(f"project {a.project} has no {label} issue type: {[t['name'] for t in types]}")
    type_map = {
        "Epic": pick(lambda t: t["name"].lower() == "epic", "Epic"),
        "Story": pick(lambda t: t["name"].lower() == "story", "Story") if any(t["name"].lower() == "story" for t in types)
                 else pick(lambda t: t["name"].lower() == "task", "Story/Task"),
        "Sub-task": pick(lambda t: t.get("subtask"), "sub-task"),
    }
    print("issue types:", type_map)

    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    created = 0
    for r in rows:
        if r["Issue Id"] in state:
            continue
        fields = {"project": {"key": a.project}, "summary": r["Summary"], "description": r["Description"],
                  "issuetype": {"name": type_map[r["Issue Type"]]}, "labels": r["Labels"]}
        if r["Parent Id"]:
            parent_key = state.get(r["Parent Id"])
            if not parent_key:
                print(f"skip {r['Issue Id']}: parent {r['Parent Id']} not created")
                continue
            fields["parent"] = {"key": parent_key}
        res = jira.call("POST", "/rest/api/2/issue", {"fields": fields})
        state[r["Issue Id"]] = res["key"]
        STATE.write_text(json.dumps(state, indent=1))
        created += 1
        print(f"{res['key']:10} {r['Issue Type']:9} {r['Summary'][:70]}")
        time.sleep(0.15)                                            # stay well under rate limits
    print(f"done: {created} created, {len(state)} total in state file")


if __name__ == "__main__":
    main()
