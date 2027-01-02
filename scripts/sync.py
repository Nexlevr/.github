#!/usr/bin/env python3
"""Keep the Nexlevr master sheet complete.

repos.json is the master sheet. This script finds public repos that are not in it,
adds them, gives each one a sticker and a card, and rebuilds profile/README.md from the sheet.

  python3 scripts/sync.py            find new repos, then rebuild the page
  python3 scripts/sync.py --check    change nothing; exit 1 if a repo is missing
  python3 scripts/sync.py --offline  rebuild the page without asking GitHub

Needs only Python 3. Set GITHUB_TOKEN to avoid GitHub's low limit for guests.
"""
import argparse, base64, datetime, html, json, os, random, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHEET, PAGE, CARDS = ROOT / "repos.json", ROOT / "profile/README.md", ROOT / "art/cards"
RAW = "https://raw.githubusercontent.com/Nexlevr/.github/main/"
PLACEHOLDER = "New from Nexlevr"  # used until the repo has a description
MAX_REMOVALS = 3  # more than this at once looks like a mistake, so nothing is removed
esc = lambda s: html.escape(str(s), quote=True)


# ---------- GitHub
def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={"Accept": "application/vnd.github+json", "User-Agent": "nexlevr-master-sheet"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def public_repos(owners):
    found = []
    for o in owners:
        page = 1
        while True:
            kind = "orgs/%s/repos?type=public" if o["type"] == "org" else "users/%s/repos?type=owner"
            batch = api("/" + kind % o["login"] + f"&per_page=100&page={page}")
            found += [r for r in batch if not r.get("private") and r.get("visibility", "public") == "public"]
            if len(batch) < 100:
                break
            page += 1
    return found


# ---------- the sheet
def nice_name(name):
    return re.sub(r"[-_.]+", " ", name).strip()


def short(text, limit=90):
    text = re.sub(r"\s+", " ", text or "").strip()
    first = re.split(r"(?<=[.!?])\s", text)[0]
    text = (first if len(first) <= limit else text[:limit].rsplit(" ", 1)[0] + "…")
    return text[:-1] if text.endswith(".") else text


def new_row(r, sections, parent):
    """Decide where a new repo goes. A topic of learn, build or play wins."""
    topics = [t for t in r.get("topics", []) if t in sections]
    row = {"repo": r["full_name"], "id": r["id"], "title": nice_name(r["name"]), "what": short(r.get("description")) or PLACEHOLDER,
           "section": topics[0] if topics else "open-source" if r.get("fork") else "new", "link": r["html_url"], "added": datetime.date.today().isoformat()}
    if (r.get("homepage") or "").startswith("https://"):
        row["live"] = r["homepage"]
    if r.get("fork"):
        row.update(title=r["name"], group="more")
        src = parent(r["full_name"])
        if src:
            row["original"] = src["full_name"]
            row["licence"] = ((src.get("license") or {}).get("spdx_id") or "see the repo").replace("NOASSERTION", "see the repo")
    row["art"] = f"{RAW}art/cards/{r['full_name'].replace('/', '--')}.svg"
    return row


def keep_fresh(row, r, sections):
    """A repo that was added in a hurry gets its place, text and live link as soon as GitHub has them."""
    topics = [t for t in r.get("topics", []) if t in sections and t != "new"]
    if row["section"] == "new" and topics:
        row["section"] = topics[0]
    if row["what"] == PLACEHOLDER and short(r.get("description")):
        row["what"] = short(r["description"])
    if row.get("added") and not row.get("live") and (r.get("homepage") or "").startswith("https://"):
        row["live"] = r["homepage"]


def give_stickers(sheet):
    """Every repo gets its own sticker on the hosted page. New ones take the next unused sticker from the list."""
    used = {x.get("sticker") for x in sheet["items"]}
    spare = [s for s in sheet["stickers"] if s not in used] or sheet["stickers"]
    for n, row in enumerate(x for x in sheet["items"] if not x.get("sticker")):
        row["sticker"] = spare[n % len(spare)]


def update(sheet, live, parent):
    ignore = {x.lower() for x in sheet["ignore"]}
    live = [r for r in live if r["full_name"].lower() not in ignore]
    by_id, by_name = {r["id"]: r for r in live}, {r["full_name"].lower(): r for r in live}
    added, removed, kept = [], [], set()
    for row in [x for x in sheet["items"] if x.get("repo")]:
        r = by_id.get(row.get("id")) or by_name.get(row["repo"].lower())
        if not r:
            removed.append(row)
            continue
        kept.add(r["id"])
        if row["repo"] != r["full_name"]:  # renamed or moved
            row["link"] = row["link"].replace(row["repo"], r["full_name"])
            row["repo"] = r["full_name"]
        row["id"] = r["id"]
        keep_fresh(row, r, {s["id"] for s in sheet["sections"]})
    for r in sorted(live, key=lambda x: x["id"]):
        page = (r.get("homepage") or "").rstrip("/")
        known = next((x for x in sheet["items"] if page and not x.get("repo") and not x.get("sheet_only") and x["link"].rstrip("/") == page), None)
        if r["id"] in kept:
            continue
        if known:  # its website was listed while the repo was still private
            known.update(repo=r["full_name"], id=r["id"], live=known["link"], link=r["html_url"])
        else:
            added.append(new_row(r, {s["id"] for s in sheet["sections"]}, parent))
    if len(removed) > MAX_REMOVALS:
        print(f"::warning::{len(removed)} repos look missing. That is too many to trust, so none were removed.")
        removed = []
    sheet["items"] = [x for x in sheet["items"] if x not in removed] + added
    give_stickers(sheet)
    sheet["checked"] = datetime.date.today().strftime("%Y-%m")
    return added, removed


# ---------- cards for new repos
def card(row):
    fork, rnd = row["section"] == "open-source", random.Random(row["repo"])
    W, H = 640, 210 if fork else 430
    bg, dot, head, sub, edge = [("#DC1411", "#B40C0A", "#FBEEDA", "#FFFFFF", "#FBEEDA"), ("#13110F", "#4A0D0C", "#FBEEDA", "#FFFFFF", "#FBEEDA"), ("#FBEEDA", "#F2C6AE", "#13110F", "#2A241F", "#FFFFFF")][rnd.randrange(3)]
    x0, y0, x1, y1 = (16, 16, 624, 192) if fork else (22, 82, 618, 414)

    def torn(m):
        pts, n = [], 0.0
        a, b, c, d = x0 - m, y0 - m, x1 + m, y1 + m
        for n_side, (sx, sy, ex, ey) in enumerate([(a, b, c, b), (c, b, c, d), (c, d, a, d), (a, d, a, b)]):
            steps = int(max(abs(ex - sx), abs(ey - sy)) / 16)
            for i in range(steps):
                n = n * 0.72 + (rnd.random() - 0.5) * 7
                px, py = sx + (ex - sx) * i / steps, sy + (ey - sy) * i / steps
                pts.append(f"{px:.1f} {py + n:.1f}" if n_side % 2 == 0 else f"{px + n:.1f} {py:.1f}")
        return "M" + "L".join(pts) + "Z"

    dots, step, line, y = [], 17, 0, y0 + 6
    while y < y1 - 4:
        x = x0 + (step / 2 if line % 2 else 0)
        while x < x1 - 6:
            r = min(1, max(0, ((x - x0) / (x1 - x0) - 0.36) / 0.5)) * (1 - 0.45 * abs((y - y0) / (y1 - y0) - 0.45) * 2)
            if r > 0.08:
                dots.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r * 9:.1f}"/>')
            x += step
        y, line = y + step * 0.86, line + 1

    def wrap(text, width):
        out = [""]
        for w in text.split():
            if out[-1] and len(out[-1]) + len(w) >= width:
                out.append("")
            out[-1] = (out[-1] + " " + w).strip()
        return out[:1] + [" ".join(out[1:])[:width - 1].rstrip() + "…"] if len(out) > 2 else out

    data = lambda p: base64.b64encode((ROOT / "art" / p).read_bytes()).decode()
    font = lambda name, file, weight: f'@font-face{{font-family:{name};font-weight:{weight};src:url(data:font/woff2;base64,{data("fonts/" + file)})}}'
    robot = f'<image href="data:image/webp;base64,{data("robot.webp")}" '
    title, parts = row["title"], []
    if fork:
        parts += [font("G", "space-grotesk-700.woff2", 700), font("G", "space-grotesk-500.woff2", 500)]
        size = min(33, 440 / (0.6 * max(1, len(title))))
        lines = wrap(row["what"], 31)
        body = robot + f'x="38" y="44" width="106" height="116"/><text x="164" y="{86 if len(lines) > 1 else 98}" fill="{head}" font-size="{size:.0f}" font-weight="700">{esc(title)}</text>'
        body += "".join(f'<text x="164" y="{(122 if len(lines) > 1 else 136) + i * 33}" fill="{sub}" font-size="25" font-weight="500">{esc(t)}</text>' for i, t in enumerate(lines))
    else:
        parts += [font("A", "anton.woff2", 400), font("G", "space-grotesk-500.woff2", 500)]
        size = min(66, 540 / (0.43 * max(1, len(title))))
        lines = wrap(row["what"], 37)
        up = 24 if len(lines) > 1 else 0
        body = robot + f'x="440" y="6" width="160" height="240"/><text x="50" y="{318 - up}" fill="{head}" font-size="{size:.0f}" style="font-family:A,Impact,sans-serif">{esc(title.upper())}</text>'
        body += "".join(f'<text x="52" y="{366 - up + i * 32}" fill="{sub}" font-size="27" font-weight="500">{esc(t)}</text>' for i, t in enumerate(lines))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img"><title>{esc(title)}: {esc(row["what"])}</title>'
            f'<style>{"".join(parts)}text{{font-family:G,Arial,sans-serif}}</style><path d="{torn(8)}" fill="{edge}"/><path d="{torn(0)}" fill="{bg}"/><g fill="{dot}">{"".join(dots)}</g>{body}</svg>\n')


# ---------- the page at github.com/Nexlevr
def page(sheet):
    t, out = sheet["page"], ["<!-- Made by scripts/sync.py. Do not edit this file. Edit repos.json instead. -->"]
    art, rows = t["art"], [r for r in sheet["items"] if not r.get("sheet_only")]
    cards = lambda some: '<p align="center">\n' + "\n".join(f'<a href="{esc(r["link"])}"><img src="{esc(r["art"])}" width="270" alt="{esc(r["title"])}: {esc(r["what"])}"></a>' for r in some) + "\n</p>"
    shown = [s for s in sheet["sections"] if any(r["section"] == s["id"] for r in rows)]
    nav = [f'<a href="#{s["id"]}"><strong>{esc(s["nav"])}</strong></a>' for s in shown] + ['<a href="#talk"><strong>Talk to us</strong></a>']
    out += [f'<h1 align="center"><a href="{t["home"]}"><img src="{art}banners/everything-nexlevr.webp" alt="Everything Nexlevr: every repo on one page" width="100%"></a></h1>',
            '<p align="center">' + "<br>".join(esc(x) for x in t["intro"]) + "</p>",
            '<p align="center">' + " &nbsp;|&nbsp; ".join(f'<a href="{esc(x["link"])}"><strong>{esc(x["text"])}</strong></a>' for x in t["places"]) + "</p>", '<p align="center">' + " &nbsp;|&nbsp; ".join(nav) + "</p>",
            '<p align="center">\n' + "\n".join(f'<a href="{esc(b["link"])}"><img src="{art}cards/{b["card"]}.webp" width="270" alt="{esc(b["alt"])}"></a>' for b in t["buttons"]) + "\n</p>",
            f'<p align="center"><a href="{t["sheet"]}"><img src="{art}repos/section-sheet.webp" alt="Search the master sheet" width="100%"></a></p>']
    for s in shown:
        mine = [r for r in rows if r["section"] == s["id"]]
        out += [f'<a name="{s["id"]}"></a>', f'<h2 align="center"><img src="{art}repos/section-{s["id"]}.webp" alt="{esc(s["title"])}" width="100%"></h2>', s["intro"]]
        if s.get("groups"):
            for g in s["groups"]:
                some = [r for r in mine if r.get("group") == g["id"]]
                if some:
                    out += [f'<h3 align="center">{esc(g["title"])}</h3>', cards(some)]
            credit = [r for r in mine if r.get("original")]
            cell = lambda x: esc(x).replace("|", "\\|")
            out.append("<details>\n<summary><strong>Credits: who made each project</strong></summary>\n<br>\n\n| Project | Original | Licence |\n|---|---|---|\n" + "\n".join(f'| {cell(r["title"])} | [{cell(r["original"])}](https://github.com/{r["original"]}) | {cell(r.get("licence", "see the repo"))} |' for r in credit) + "\n\n</details>")
        else:
            out.append(cards(mine))
            live = [r for r in mine if r.get("live") and r["live"] != r["link"]]
            if live:
                out.append('<p align="center"><strong>Try it live:</strong> ' + " &nbsp;·&nbsp; ".join(f'<a href="{esc(r["live"])}">{esc(r["title"])}</a>' for r in live) + "</p>")
    out += ['<a name="talk"></a>', f'<h2 align="center"><img src="{art}repos/section-talk.webp" alt="Talk to us" width="100%"></h2>', "\n".join("- " + x for x in t["talk"])]
    return "\n\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="change nothing; exit 1 if the sheet is out of date")
    ap.add_argument("--offline", action="store_true", help="rebuild the page without asking GitHub")
    ap.add_argument("--listing", help="read the repo list from a JSON file instead of GitHub (for tests)")
    a = ap.parse_args()
    sheet = json.loads(SHEET.read_text(encoding="utf-8"))
    added, removed = [], []
    if not a.offline:
        live = json.loads(Path(a.listing).read_text()) if a.listing else public_repos(sheet["owners"])
        parent = (lambda n: None) if a.listing else (lambda n: api("/repos/" + n).get("parent"))
        added, removed = update(sheet, live, parent)
    for r in added:
        print("new:", r["repo"], "->", r["section"])
    for r in removed:
        print("gone:", r["repo"])
    text, md = json.dumps(sheet, indent=2, ensure_ascii=False) + "\n", page(sheet)
    if a.check:
        ok = not added and not removed and PAGE.read_text(encoding="utf-8") == md
        print("The master sheet is complete." if ok else "The master sheet is out of date. Run: python3 scripts/sync.py")
        sys.exit(0 if ok else 1)
    CARDS.mkdir(parents=True, exist_ok=True)
    wanted = {r["art"].rsplit("/", 1)[1]: r for r in sheet["items"] if r.get("art", "").startswith(RAW + "art/cards/")}
    for name, r in wanted.items():
        (CARDS / name).write_text(card(r), encoding="utf-8")
    for old in CARDS.glob("*.svg"):
        if old.name not in wanted:
            old.unlink()
    SHEET.write_text(text, encoding="utf-8")
    PAGE.write_text(md, encoding="utf-8")
    print("The master sheet is up to date.")


if __name__ == "__main__":
    main()
