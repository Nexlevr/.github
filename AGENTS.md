# Instructions for AI agents

This repo holds the Nexlevr master sheet and the page at [github.com/Nexlevr](https://github.com/Nexlevr).

## The rule

**If you create, rename, publish or delete a public Nexlevr repo, update the master sheet in the same task.** The task is not finished until the check below passes.

1. Give the new repo a one-line description, a topic (`learn`, `build` or `play`) and a README that links back to https://github.com/Nexlevr.
2. In this repo, run `python3 scripts/sync.py`. It adds the repo, gives it a sticker and a card, and rebuilds the page.
3. Improve the new entry in `repos.json` if needed: a short `title`, a plain `what`, the right `section`, and a `sticker` that fits (a name from Nexlevr-Assets/stickers that no other repo uses).
4. Run `python3 scripts/sync.py` again, then `python3 scripts/sync.py --check`. It must say the sheet is complete.
5. Commit `repos.json`, `profile/README.md` and `art/cards/` together.

If you can't reach this repo, tell the person. An hourly job adds missing repos, so nothing is lost.

## Files

| File | What it is |
|---|---|
| `repos.json` | The master sheet. The only file to edit by hand |
| `scripts/sync.py` | Finds new repos and rebuilds the page. Python 3, no packages |
| `.github/workflows/sync.yml` | Runs the script every hour |
| `profile/README.md` | The page people see. Made by the script, never edited |
| `art/` | Fonts, the robot and the cards made for new repos |
| `CONTRIBUTING.md` | The same rule, written for people |

The [hosted master sheet](https://nexlevr.github.io/Nexlevr/repos/) reads `repos.json` directly. Its code is in [Nexlevr/repos](https://github.com/Nexlevr/Nexlevr/tree/main/repos).

## Style

- Plain words, short sentences, no totals such as "44 courses".
- Never list private repos, and never add secrets or private details.
- Credit the original author of every fork.
