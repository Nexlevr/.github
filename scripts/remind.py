#!/usr/bin/env python3
"""Keep one open issue that lists Nexlevr repos that are not connected yet.

Runs after sync.py, every hour. It opens the issue when something is missing, keeps it up to
date, and closes it when everything is done. Forks and private repos are left alone.

  python3 scripts/remind.py          update the issue (needs GITHUB_TOKEN)
  python3 scripts/remind.py --dry    only print the list
"""
import json, os, sys, urllib.error, urllib.request
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import connect, sync

HOME, TITLE = "Nexlevr/.github", "Repos to connect"


def call(path, method="GET", body=None, raw=False):
    req = urllib.request.Request("https://api.github.com" + path, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"Accept": "application/vnd.github.raw+json" if raw else "application/vnd.github+json", "User-Agent": "nexlevr-master-sheet"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace") if raw else json.load(r)


def text(repo, path):
    try:
        return call(f"/repos/{repo}/contents/{path}", raw=True)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return ""
        raise


def todo(sheet, repos, text=text):
    """One entry per repo that still needs something: {full name: [what to do]}."""
    rows, skip, out = {r["repo"].lower(): r for r in sheet["items"] if r.get("repo")}, {x.lower() for x in sheet["ignore"]}, {}
    for r in sorted(repos, key=lambda x: x["full_name"].lower()):
        name = r["full_name"]
        if r.get("fork") or r.get("archived") or not r.get("size", 1) or name.lower() in skip:
            continue
        row, need = rows.get(name.lower(), {}), []
        if row.get("what") == sync.PLACEHOLDER:
            need.append("Write a one-line description in the repo's settings")
        if row.get("section") == "new":
            need.append("Add a topic in the repo's settings: `learn`, `build` or `play`")
        readme = text(name, "README.md")
        if not connect.RULE_RE.search(text(name, "AGENTS.md")) or any(u not in readme for u in (connect.SITE, connect.PROOF, connect.SHEET)) or not text(name, str(connect.WORKFLOW)):
            need.append(f"Connect it. Run this in the repo's folder and commit: `{connect.FIX}`")
        if need:
            out[name] = need
    return out


def body(things):
    lines = ["Every Nexlevr repo must be in the [master sheet](https://nexlevr.github.io/Nexlevr/repos/) and link to everything else. These still need something:", ""]
    for name, need in things.items():
        lines += [f"### [{name}](https://github.com/{name})", ""] + [f"- [ ] {x}" for x in need] + [""]
    return "\n".join(lines + ["This list updates itself every hour and closes when everything is done. The rule is in [CONTRIBUTING.md](https://github.com/Nexlevr/.github/blob/main/CONTRIBUTING.md)."])


def main():
    sheet = json.loads(sync.SHEET.read_text(encoding="utf-8"))
    things = todo(sheet, sync.public_repos([o for o in sheet["owners"] if o["type"] == "org"]))
    for name, need in things.items():
        print(name + ": " + "; ".join(need))
    if not things:
        print("Every repo is connected.")
    if "--dry" in sys.argv:
        return
    mine = next((i for i in call(f"/repos/{HOME}/issues?state=open&per_page=100") if i["title"] == TITLE and "pull_request" not in i), None)
    if things and not mine:
        call(f"/repos/{HOME}/issues", "POST", {"title": TITLE, "body": body(things)})
    elif things and mine["body"] != body(things):
        call(f"/repos/{HOME}/issues/{mine['number']}", "PATCH", {"body": body(things)})
    elif mine and not things:
        call(f"/repos/{HOME}/issues/{mine['number']}", "PATCH", {"state": "closed", "state_reason": "completed"})


if __name__ == "__main__":
    main()
