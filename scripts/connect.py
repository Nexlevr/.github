#!/usr/bin/env python3
"""Connect a repo to Nexlevr, or check that it still is.

Run it inside any Nexlevr repo:

  curl -sL https://raw.githubusercontent.com/Nexlevr/.github/main/scripts/connect.py | python3 -
  curl -sL https://raw.githubusercontent.com/Nexlevr/.github/main/scripts/connect.py | python3 - --check

The first command adds the Nexlevr rule to AGENTS.md, the links to README.md and a check that
runs on every commit. Your own text stays as it is. The second changes nothing and says what is
missing. Needs only Python 3.
"""
import argparse, datetime, json, os, re, sys, urllib.request
from pathlib import Path

SITE, PROOF, SHEET = "https://nexlevr.janeeshp.com", "https://nexproof.janeeshp.com", "https://nexlevr.github.io/Nexlevr/repos/"
DATA = "https://raw.githubusercontent.com/Nexlevr/.github/main/repos.json"
ART = "https://raw.githubusercontent.com/Nexlevr/Nexlevr-Assets/main/repos/section-all.webp"
FIX = "curl -sL https://raw.githubusercontent.com/Nexlevr/.github/main/scripts/connect.py | python3 -"
# Addresses that have moved.
OLD = {"forms.gle/HyfprducMprNCnbH9": PROOF + "/#apply", "docs.google.com/forms/d/e/1FAIpQLSdmv2HAImzjL8SfzElVfBUAARZra5vKhIWvVmnhsD6NSEkzHw": PROOF + "/#apply", "nexlevr.janeeshp.com/tasks": PROOF, "nexlevr.app": SITE}

RULE = f"""<!-- nexlevr-rule:start -->
## The Nexlevr rule, for people and AI agents

This repo is part of [Nexlevr](https://github.com/Nexlevr). Everything stays connected:

| What | Where |
|---|---|
| Main website | {SITE} |
| Courses, tasks, applying and submitting work | {PROOF} |
| Every repo | [The master sheet]({SHEET}) |

1. **Before you finish a commit here, check this repo's entry in the master sheet.** If its name, purpose or live link has changed, update [repos.json](https://github.com/Nexlevr/.github/blob/main/repos.json) in the same task.
2. **If you create, rename or delete a public Nexlevr repo, update the master sheet in the same task.** Follow [these steps](https://github.com/Nexlevr/.github/blob/main/AGENTS.md).
3. **Use the right address.** Link to the main website for Nexlevr and its services. Link to NexProof for anything about courses, tasks, applying or submitting.
4. **Keep this section**, the links at the end of `README.md` and `.github/workflows/master-sheet.yml`. A check runs on every commit and fails if they are missing.
<!-- nexlevr-rule:end -->
"""
LINKS = f"""<!-- nexlevr-links:start -->
<p align="center"><a href="{SITE}"><strong>Nexlevr website</strong></a> &nbsp;|&nbsp; <a href="{PROOF}"><strong>Courses and tasks on NexProof</strong></a> &nbsp;|&nbsp; <a href="{SHEET}"><strong>Every repo</strong></a></p>

<p align="center"><a href="https://github.com/Nexlevr"><img src="{ART}" alt="See every Nexlevr repo" width="100%"></a></p>
<!-- nexlevr-links:end -->
"""
CHECK = """name: Master sheet

# Checks that this repo is in the Nexlevr master sheet and still links to everything.
# The check itself lives in Nexlevr/.github, so it is the same in every repo.
on:
  push:
    branches: [main, master]
  pull_request:
  workflow_dispatch:

permissions:
  contents: read

jobs:
  connected:
    uses: Nexlevr/.github/.github/workflows/check-repo.yml@main
"""
RULE_RE, LINKS_RE = re.compile(r"<!-- nexlevr-rule:start -->.*?<!-- nexlevr-rule:end -->\n?", re.S), re.compile(r"<!-- nexlevr-links:start -->.*?<!-- nexlevr-links:end -->\n?", re.S)
# The link strip used before this script existed.
STRIP_RE = re.compile(r'<!-- see-every-repo -->\n<p align="center"><a href="https://github\.com/Nexlevr"><img [^>]*></a></p>\n?')
WORKFLOW = Path(".github/workflows/master-sheet.yml")


def read(p):
    return p.read_text(encoding="utf-8") if p.exists() else ""


def connect(root):
    """Add what is missing. Returns the files that changed."""
    new, agents, claude, readme, flow = {}, root / "AGENTS.md", root / "CLAUDE.md", root / "README.md", root / WORKFLOW
    a = read(agents)
    new[agents] = RULE_RE.sub(lambda m: RULE, a) if RULE_RE.search(a) else (a.rstrip() + "\n\n" if a.strip() else "# Instructions for people and AI agents\n\n") + RULE
    c = read(claude)
    if "AGENTS.md" not in c:  # Claude Code reads CLAUDE.md, other agents read AGENTS.md
        new[claude] = (c.rstrip() + "\n\n" if c.strip() else "") + "@AGENTS.md\n"
    r = read(readme)
    body = LINKS_RE.sub("", r) if LINKS_RE.search(r) else STRIP_RE.sub("", r)
    new[readme] = (body.rstrip() + "\n\n" if body.strip() else f"# {root.resolve().name}\n\n") + LINKS
    new[flow] = CHECK
    changed = [p for p, text in new.items() if read(p) != text]
    for p in changed:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(new[p], encoding="utf-8")
    return [str(p.relative_to(root)) for p in changed]


def missing(root):
    """What must be fixed in the files of this repo."""
    bad, readme = [], read(root / "README.md")
    if not RULE_RE.search(read(root / "AGENTS.md")):
        bad.append("AGENTS.md does not have the Nexlevr rule")
    if not (root / WORKFLOW).exists():
        bad.append(f"{WORKFLOW} is missing")
    for name, url in (("the main website", SITE), ("NexProof", PROOF), ("the master sheet", SHEET)):
        if url not in readme:
            bad.append(f"README.md does not link to {name}: {url}")
    return bad


def moved(root):
    """Files that still use an address that has moved."""
    found = []
    for p in sorted(root.rglob("*")):
        if p.suffix in {".md", ".html", ".txt", ".json", ".js"} and ".git" not in p.parts and "node_modules" not in p.parts and p.is_file() and p.stat().st_size < 2_000_000:
            text = p.read_text(encoding="utf-8", errors="ignore")
            found += [f"{p.relative_to(root)}: {old} has moved to {to}" for old, to in OLD.items() if old in text]
    return found


def listed(event):
    """Is this repo in the sheet? Returns (problem, note). New repos get a day, because they are added by themselves."""
    repo = event.get("repository") or {}
    name = repo.get("full_name") or os.environ.get("GITHUB_REPOSITORY", "")
    if not name or repo.get("private"):
        return None, "This repo is private, so it is not listed." if name else None
    with urllib.request.urlopen(urllib.request.Request(DATA, headers={"User-Agent": "nexlevr-check"}), timeout=30) as r:
        sheet = json.load(r)
    row = next((x for x in sheet["items"] if x.get("repo") and (x.get("id") == repo.get("id") or x["repo"].lower() == name.lower())), None)
    if row:
        return None, f"In the master sheet as \"{row['title']}: {row['what']}\". If that is no longer right, update repos.json in Nexlevr/.github."
    born = repo.get("created_at")
    born = datetime.datetime.fromtimestamp(born, datetime.timezone.utc) if isinstance(born, (int, float)) else datetime.datetime.fromisoformat(born.replace("Z", "+00:00")) if born else None
    if born and datetime.datetime.now(datetime.timezone.utc) - born < datetime.timedelta(days=1):
        return None, "This repo is new. It will join the master sheet by itself soon."
    return f"{name} is not in the master sheet. Follow https://github.com/Nexlevr/.github/blob/main/AGENTS.md", None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", nargs="?", default=".", help="the repo's folder (default: here)")
    ap.add_argument("--check", action="store_true", help="change nothing; exit 1 if something is missing")
    a = ap.parse_args()
    root, ci = Path(a.folder), bool(os.environ.get("GITHUB_ACTIONS"))
    say = lambda kind, text: print(f"::{kind}::{text}" if ci and kind != "ok" else ("" if kind == "ok" else kind.upper() + ": ") + text)
    if not a.check:
        done = connect(root)
        print("\n".join(["Connected to Nexlevr. Changed:"] + ["  " + x for x in done]) if done else "Already connected to Nexlevr.")
        for x in moved(root):
            say("warning", x)
        print("Next: make sure the repo is in the master sheet. See https://github.com/Nexlevr/.github/blob/main/AGENTS.md")
        return
    event = json.loads(read(Path(os.environ["GITHUB_EVENT_PATH"]))) if os.environ.get("GITHUB_EVENT_PATH") else {}
    bad = missing(root)
    try:
        problem, note = listed(event)
    except OSError as e:  # no internet, or GitHub is slow: do not fail the commit for that
        problem, note = None, f"The master sheet could not be read just now ({e})."
    for x in bad + ([problem] if problem else []):
        say("error", x)
    for x in moved(root):
        say("warning", x)
    if note:
        say("notice", note)
    if bad:
        say("error", "To fix the files, run this in the repo's folder and commit: " + FIX)
    if bad or problem:
        sys.exit(1)
    say("ok", "Connected: rule, links and master sheet are all in place.")


if __name__ == "__main__":
    main()
