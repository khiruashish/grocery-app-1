#!/usr/bin/env python3
"""Build a Jira CSV import file from this playbook.

Reads:
  docs/plan/phase-01..10-*.md      -> one Epic per phase, one Story per day, one Sub-task per bullet
  docs/blueprint/functionality.md  -> feature IDs attached to the day that builds them; Later features as Stories
  docs/plan/phase-11-growth.md     -> one Epic per growth week (row), holding its Later features

Writes:
  docs/assets/jira/grocery-jira-import.csv

Run from the repo root:  python3 tools/build_jira_csv.py
"""
import collections
import csv
import math
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAN = ROOT / "docs" / "plan"
CATALOG = ROOT / "docs" / "blueprint" / "functionality.md"
GROWTH = PLAN / "phase-11-growth.md"
OUT = ROOT / "docs" / "assets" / "jira" / "grocery-jira-import.csv"
MAX_LABELS = 12


def to_wiki(md: str) -> str:
    """Markdown -> Jira wiki markup (just the bits this playbook uses)."""
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", md)            # links -> text
    s = re.sub(r"\*\*(.+?)\*\*", r"*\1*", s)                    # bold
    s = re.sub(r"`([^`]+)`", r"{{\1}}", s)                      # code
    return s.strip()


def plain(md: str) -> str:
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", md)
    s = s.replace("**", "").replace("`", "")
    return re.sub(r"\s+", " ", s).strip()


def label(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "-", s.strip()).strip("-").lower()


def parse_catalog():
    text = CATALOG.read_text(encoding="utf-8")
    rows = re.findall(r"^\| ([A-Z]{3}-\d{3}) \| (.+?) \| (MVP|Later) \| (.+?) \| (Day|Week) (\d+) \|$", text, re.M)
    feats = [dict(id=r[0], name=plain(r[1]), tag=r[2], service=plain(r[3]), unit=r[4], n=int(r[5])) for r in rows]
    ids = [f["id"] for f in feats]
    dups = {i for i in ids if ids.count(i) > 1}
    if dups:
        raise SystemExit(f"duplicate feature ids in catalog: {sorted(dups)}")
    return feats


def parse_plan():
    phases = []
    for f in sorted(PLAN.glob("phase-[0-9][0-9]-*.md")):
        if f.name.startswith("phase-11"):
            continue
        text = f.read_text(encoding="utf-8")
        title = plain(re.search(r"^# (.+)$", text, re.M).group(1))
        goal = re.search(r'<div class="gp-banner" markdown>\n(.+?)\n</div>', text, re.S)
        days = []
        for m in re.finditer(
            r'<span class="gp-num"><small>DAY</small>(\d+)</span>\n\n### (.+?)\n(.*?)\n'
            r'<div class="gp-done" markdown>\*\*Done when:\*\* (.+?)</div>', text, re.S):
            bullets = []
            for line in m.group(3).splitlines():
                if line.startswith("- "):
                    bullets.append(line[2:].strip())
                elif line.strip() and bullets:                 # wrapped continuation of the previous bullet
                    bullets[-1] += " " + line.strip()
            days.append(dict(n=int(m.group(1)), title=plain(m.group(2)), bullets=bullets,
                             done=re.sub(r"\s+", " ", m.group(4)).strip()))
        phases.append(dict(num=int(f.name[6:8]), title=title, goal=goal.group(1) if goal else "", days=days))
    found = sorted(d["n"] for p in phases for d in p["days"])
    if found != list(range(1, 101)):
        raise SystemExit(f"plan days are not exactly 1..100: missing {sorted(set(range(1, 101)) - set(found))}")
    return phases


def parse_growth():
    text = GROWTH.read_text(encoding="utf-8")
    weeks = []
    for m in re.finditer(r"^\| (\d+)(?:–(\d+))? \| (.+?) \| (.+?) \| (.+?) \|$", text, re.M):
        lo, hi = int(m.group(1)), int(m.group(2) or m.group(1))
        weeks.append(dict(lo=lo, hi=hi, title=plain(m.group(3)), why=plain(m.group(5))))
    return weeks


def main():
    feats = parse_catalog()
    phases = parse_plan()
    weeks = parse_growth()
    by_day = collections.defaultdict(list)
    for f in feats:
        if f["unit"] == "Day":
            by_day[f["n"]].append(f)

    rows = []

    def add(issue_id, parent, itype, summary, desc, labels, priority="Medium"):
        rows.append(dict(id=issue_id, parent=parent, type=itype, summary=summary[:250],
                         desc=desc, labels=[label(x) for x in labels if x][:MAX_LABELS], priority=priority))

    for p in phases:
        epic = f"EP-{p['num']:02d}"
        add(epic, "", "Epic", p["title"],
            to_wiki(p["goal"]) + "\n\nSource: docs/plan/ in the playbook repository.",
            ["mvp", f"phase-{p['num']:02d}"], "High")
        for d in p["days"]:
            sprint = math.ceil(d["n"] / 10)
            story = f"D-{d['n']:03d}"
            fl = by_day.get(d["n"], [])
            desc = ["h3. Tasks"] + ["* " + to_wiki(b) for b in d["bullets"]]
            desc += ["", "h3. Definition of done", to_wiki(d["done"])]
            if fl:
                desc += ["", "h3. Features delivered"] + [f"* {f['id']} — {f['name']} ({f['service']})" for f in fl]
            desc += ["", f"How-to: Solution tab → Day {d['n']}."]
            add(story, epic, "Story", f"Day {d['n']} · {d['title']}", "\n".join(desc),
                ["mvp", f"phase-{p['num']:02d}", f"sprint-{sprint:02d}", f"day-{d['n']:03d}"] + [f["id"] for f in fl],
                "High" if p["num"] >= 4 else "Medium")
            for i, b in enumerate(d["bullets"], 1):
                add(f"{story}-{i}", story, "Sub-task", plain(b), to_wiki(b),
                    [f"day-{d['n']:03d}", f"sprint-{sprint:02d}"])

    later = [f for f in feats if f["unit"] == "Week"]
    for w in weeks:
        epic = f"EP-W{w['lo']:02d}"
        span = f"Week {w['lo']}" + (f"–{w['hi']}" if w["hi"] != w["lo"] else "")
        sprint = 10 + math.ceil((w["lo"] - 20) / 2)
        add(epic, "", "Epic", f"{span} · {w['title']}"[:250], f"Why now: {w['why']}",
            ["growth", f"week-{w['lo']:02d}", f"sprint-{sprint:02d}"])
        for f in later:
            if w["lo"] <= f["n"] <= w["hi"]:
                add(f"F-{f['id']}", epic, "Story", f"{f['id']} · {f['name']}",
                    f"Feature *{f['id']}* from the functionality catalog.\nOwner service: {f['service']}\n"
                    f"Planned: Week {f['n']}.\n\nh3. Acceptance criteria\n* (write Given/When/Then before the sprint starts)",
                    ["growth", f"week-{f['n']:02d}", f"sprint-{sprint:02d}", f["id"], "svc-" + f["service"].split(",")[0].split(" ")[0]])
    orphan = [f["id"] for f in later if not any(w["lo"] <= f["n"] <= w["hi"] for w in weeks)]
    if orphan:
        raise SystemExit(f"Later features with no growth week row: {orphan}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    header = ["Issue Id", "Parent Id", "Issue Type", "Summary", "Description", "Priority"] + ["Labels"] * MAX_LABELS
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        for r in rows:
            w.writerow([r["id"], r["parent"], r["type"], r["summary"], r["desc"], r["priority"]]
                       + r["labels"] + [""] * (MAX_LABELS - len(r["labels"])))
    counts = collections.Counter(r["type"] for r in rows)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(rows)} issues {dict(counts)}; "
          f"{len(feats)} features ({sum(1 for f in feats if f['tag'] == 'MVP')} MVP)")


if __name__ == "__main__":
    main()
