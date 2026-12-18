#!/usr/bin/env python3
"""Build the Jira backlog for the "All 26 Services" tab.

Reads:
  docs/services/*.md (each guide page)  -> one Epic per page
                                           one Story per feature row (with acceptance criteria)
                                           one Story per build step, one Sub-task per task bullet
  docs/blueprint/functionality.md       -> checks that every Later feature is on exactly one page,
                                           in the right week, and built by exactly one step
  docs/assets/jira/grocery-jira-import.csv (built by build_jira_csv.py)
                                        -> copied without its growth part (EP-W*, F-*) as an MVP-only file

Writes:
  docs/assets/jira/grocery-services-jira-import.csv
  docs/assets/jira/grocery-jira-mvp-only.csv

Run from the repo root, after build_jira_csv.py:  python3 tools/build_services_jira_csv.py
"""
import collections
import csv
import math
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ROOT / "docs" / "services"
SKIP = {"index.md", "mvp-services.md", "jira.md", "glossary.md"}
CATALOG = ROOT / "docs" / "blueprint" / "functionality.md"
MAIN_CSV = ROOT / "docs" / "assets" / "jira" / "grocery-jira-import.csv"
OUT = ROOT / "docs" / "assets" / "jira" / "grocery-services-jira-import.csv"
MVP_ONLY = ROOT / "docs" / "assets" / "jira" / "grocery-jira-mvp-only.csv"
MAX_LABELS = 12
FEATURE_ID = r"(?:[A-Z]{3}-\d{3}|NEW-[A-Z]+-\d{2})"


def to_wiki(md: str) -> str:
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", md)
    s = re.sub(r"\*\*(.+?)\*\*", r"*\1*", s)
    s = re.sub(r"`([^`]+)`", r"{{\1}}", s)
    return s.strip()


def plain(md: str) -> str:
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", md)
    s = s.replace("**", "").replace("`", "")
    return re.sub(r"\s+", " ", s).strip()


def label(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "-", s.strip()).strip("-").lower()


def sprint_for(week: int) -> int:                  # same rule as build_jira_csv.py
    return 10 + math.ceil((week - 20) / 2)


def parse_catalog():
    text = CATALOG.read_text(encoding="utf-8")
    rows = re.findall(r"^\| ([A-Z]{3}-\d{3}) \| (.+?) \| (MVP|Later) \| (.+?) \| (Day|Week) (\d+) \|$", text, re.M)
    return {r[0]: dict(name=plain(r[1]), tag=r[2], service=plain(r[3]), unit=r[4], n=int(r[5])) for r in rows}


def section(text: str, heading: str) -> str:
    m = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def parse_page(path: pathlib.Path):
    text = path.read_text(encoding="utf-8")
    err = lambda msg: SystemExit(f"{path.relative_to(ROOT)}: {msg}")
    title = plain(re.search(r"^# (.+)$", text, re.M).group(1))
    goal = re.search(r'<div class="gp-banner" markdown>\n(.+?)\n</div>', text, re.S)
    card = dict(re.findall(r"^\| \*\*([A-Za-z ]+)\*\* \| (.+?) \|$", text, re.M))
    for key in ("Type", "Service", "Build", "Jira epic"):
        if key not in card:
            raise err(f"card is missing '{key}'")
    wk = re.fullmatch(r"Weeks? (\d+)(?:–(\d+))?", card["Build"].strip())
    if not wk:
        raise err(f"bad Build value {card['Build']!r}")
    lo, hi = int(wk.group(1)), int(wk.group(2) or wk.group(1))
    epic = card["Jira epic"].strip().strip("`")

    features = []
    for m in re.finditer(rf"^\| ({FEATURE_ID}) \| (.+?) \| (.+?) \|$", section(text, "Features"), re.M):
        features.append(dict(id=m.group(1), name=plain(m.group(2)), ac=m.group(3).strip()))
    if not features:
        raise err("no feature rows under '## Features'")

    steps = []
    for m in re.finditer(
            r'<span class="gp-num"><small>STEP</small>(\d+)</span>\n\n### (.+?)\n(.*?)\n'
            r'<div class="gp-done" markdown>\*\*Done when:\*\* (.+?)</div>', text, re.S):
        bullets, feats = [], []
        for line in m.group(3).splitlines():
            if line.startswith("- "):
                bullets.append(line[2:].strip())
            elif line.startswith("**Features:**"):
                feats = re.findall(FEATURE_ID, line)
            elif line.strip() and bullets:
                bullets[-1] += " " + line.strip()
        steps.append(dict(n=int(m.group(1)), title=plain(m.group(2)), bullets=bullets, feats=feats,
                          done=re.sub(r"\s+", " ", m.group(4)).strip()))
    if [s["n"] for s in steps] != list(range(1, len(steps) + 1)):
        raise err(f"steps are not numbered 1..n: {[s['n'] for s in steps]}")

    jira = section(text, "Jira")
    lab = re.search(r"Labels:(.*?)\.\s*$", jira, re.S)
    if not lab:
        raise err("no 'Labels:' line under '## Jira'")
    labels = [label(x) for x in re.findall(r"`([^`]+)`", lab.group(1))]
    if f"week-{lo:02d}" not in labels or f"sprint-{sprint_for(lo):02d}" not in labels:
        raise err(f"labels {labels} must include week-{lo:02d} and sprint-{sprint_for(lo):02d}")
    if f"`{epic}`" not in jira:
        raise err(f"the Jira section doesn't name the epic {epic}")

    return dict(file=path.name, title=title, goal=goal.group(1) if goal else "", card=card, lo=lo, hi=hi,
                epic=epic, features=features, steps=steps, labels=labels)


def validate(pages, catalog):
    problems = []
    seen = collections.defaultdict(list)
    for p in pages:
        ids_on_page = [f["id"] for f in p["features"]]
        built = collections.Counter(i for s in p["steps"] for i in s["feats"])
        for f in p["features"]:
            seen[f["id"]].append(p["file"])
            if built[f["id"]] != 1:
                problems.append(f"{p['file']}: {f['id']} is built by {built[f['id']]} steps (must be exactly 1)")
            if f["id"].startswith("NEW-"):
                continue
            c = catalog.get(f["id"])
            if not c:
                problems.append(f"{p['file']}: {f['id']} is not in the functionality catalog")
                continue
            if c["tag"] != "Later":
                problems.append(f"{p['file']}: {f['id']} is an MVP feature; MVP services are not changed here")
            elif not p["lo"] <= c["n"] <= p["hi"]:
                problems.append(f"{p['file']}: {f['id']} is planned for Week {c['n']}, outside this page's weeks")
            if f["name"] != c["name"]:
                problems.append(f"{p['file']}: {f['id']} name differs from the catalog: {f['name']!r} vs {c['name']!r}")
        for i in built:
            if i not in ids_on_page:
                problems.append(f"{p['file']}: a step builds {i}, which isn't in the page's feature table")
    for i, files in seen.items():
        if len(files) > 1:
            problems.append(f"{i} appears on more than one page: {files}")
    later = {i for i, c in catalog.items() if c["tag"] == "Later"}
    missing = sorted(later - set(seen))
    if missing:
        problems.append(f"Later features on no page: {missing}")
    epics = [p["epic"] for p in pages]
    if len(epics) != len(set(epics)):
        problems.append(f"duplicate epic ids: {epics}")
    if problems:
        raise SystemExit("services backlog check failed:\n  " + "\n  ".join(problems))
    return len(later)


def build_rows(pages):
    rows = []

    def add(issue_id, parent, itype, summary, desc, labels, priority="Medium"):
        uniq = list(dict.fromkeys(label(x) for x in labels if x))
        rows.append(dict(id=issue_id, parent=parent, type=itype, summary=summary[:250], desc=desc,
                         labels=uniq[:MAX_LABELS], priority=priority))

    for p in sorted(pages, key=lambda p: (p["lo"], p["file"])):
        epic, short = p["epic"], p["epic"].split("-", 1)[1]
        c = p["card"]
        desc = [to_wiki(p["goal"]), "",
                f"*Type:* {plain(c['Type'])}", f"*Service:* {plain(c['Service'])}", f"*Build:* {c['Build']}"]
        for key in ("Owns", "Database", "Depends on"):
            if key in c:
                desc.append(f"*{key}:* {plain(c[key])}")
        desc += ["", f"Guide: docs/services/{p['file']} in the playbook repository (All 26 Services tab)."]
        add(epic, "", "Epic", p["title"], "\n".join(desc), p["labels"], "High")

        step_of = {i: s for s in p["steps"] for i in s["feats"]}
        for f in p["features"]:
            s = step_of[f["id"]]
            d = ["h3. Acceptance criteria", to_wiki(f["ac"]), "",
                 f"Built in: Step {s['n']} · {s['title']} ({epic}-T{s['n']})."]
            if f["id"].startswith("NEW-"):
                d.append("Proposed feature: add it to the functionality catalog if you adopt it.")
            else:
                d.append(f"Feature {f['id']} from the functionality catalog.")
            add(f"{epic}-{f['id']}", epic, "Story", f"{f['id']} · {f['name']}", "\n".join(d),
                p["labels"] + ["feature", f["id"]])

        for s in p["steps"]:
            sid = f"{epic}-T{s['n']}"
            d = ["h3. Tasks"] + ["* " + to_wiki(b) for b in s["bullets"]]
            d += ["", "h3. Definition of done", to_wiki(s["done"])]
            if s["feats"]:
                d += ["", "h3. Features delivered"] + [f"* {i}" for i in s["feats"]]
            add(sid, epic, "Story", f"{short} · Step {s['n']} · {s['title']}", "\n".join(d),
                p["labels"] + ["build-step"] + s["feats"])
            for i, b in enumerate(s["bullets"], 1):
                add(f"{sid}-{i}", sid, "Sub-task", plain(b), to_wiki(b), [l for l in p["labels"] if l != "growth"])
    return rows


def write_csv(path, rows):
    header = ["Issue Id", "Parent Id", "Issue Type", "Summary", "Description", "Priority"] + ["Labels"] * MAX_LABELS
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        for r in rows:
            w.writerow([r["id"], r["parent"], r["type"], r["summary"], r["desc"], r["priority"]]
                       + r["labels"] + [""] * (MAX_LABELS - len(r["labels"])))


def write_mvp_only():
    if not MAIN_CSV.exists():
        raise SystemExit(f"{MAIN_CSV.relative_to(ROOT)} not found: run tools/build_jira_csv.py first")
    with MAIN_CSV.open(encoding="utf-8") as fh:
        rows = list(csv.reader(fh))
    keep = [rows[0]] + [r for r in rows[1:] if not (r[0].startswith("EP-W") or r[0].startswith("F-"))]
    with MVP_ONLY.open("w", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerows(keep)
    return len(keep) - 1


def main():
    catalog = parse_catalog()
    pages = [parse_page(f) for f in sorted(PAGES.glob("*.md")) if f.name not in SKIP]
    n_later = validate(pages, catalog)
    rows = build_rows(pages)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    write_csv(OUT, rows)
    mvp = write_mvp_only()
    counts = collections.Counter(r["type"] for r in rows)
    feats = sum(len(p["features"]) for p in pages)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(rows)} issues {dict(counts)}; "
          f"{len(pages)} guides, {feats} feature stories ({n_later} catalog Later features + "
          f"{feats - n_later} proposed), {sum(len(p['steps']) for p in pages)} build steps")
    print(f"wrote {MVP_ONLY.relative_to(ROOT)}: {mvp} issues (main backlog without the growth part)")


if __name__ == "__main__":
    main()
