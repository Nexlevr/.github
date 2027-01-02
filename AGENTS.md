# Instructions for AI agents

This repo holds the Nexlevr master sheet and the page at [github.com/Nexlevr](https://github.com/Nexlevr).

## Where things live

| What | Where |
|---|---|
| Main website: services, work and contact | https://nexlevr.janeeshp.com |
| Courses, tasks, applying and submitting work | https://nexproof.janeeshp.com |
| Every repo | [The master sheet](https://nexlevr.github.io/Nexlevr/repos/) |

## The rule

**If you create, rename, publish or delete a public Nexlevr repo, update the master sheet in the same task.** The task is not finished until the checks below pass.

1. Give the new repo a one-line description and a topic (`learn`, `build` or `play`).
2. In the new repo's folder, connect it and commit what it adds:

   ```bash
   curl -sL https://raw.githubusercontent.com/Nexlevr/.github/main/scripts/connect.py | python3 -
   ```

3. In this repo, run `python3 scripts/sync.py`. It adds the repo, gives it a sticker and a card, and rebuilds the page.
4. Improve the new entry in `repos.json` if needed: a short `title`, a plain `what`, the right `section`, and a `sticker` that fits (a name from Nexlevr-Assets/stickers that no other repo uses).
5. Run `python3 scripts/sync.py` again, then `python3 scripts/sync.py --check`. It must say the sheet is complete.
6. Commit `repos.json`, `profile/README.md` and `art/cards/` together.

**If you change a repo that is already listed**, check its entry in `repos.json`. If the name, purpose or live link changed, update it in the same task.

If you can't reach this repo, tell the person. The hourly job adds missing repos, and lists what is left to do in the issue "Repos to connect".

## Files

| File | What it is |
|---|---|
| `repos.json` | The master sheet. The only file to edit by hand |
| `scripts/sync.py` | Finds new repos and rebuilds the page |
| `scripts/connect.py` | Connects a repo: adds the rule, the links and the check. With `--check` it only tests |
| `scripts/remind.py` | Keeps the issue "Repos to connect" up to date |
| `.github/workflows/sync.yml` | Runs `sync.py` and `remind.py` on a timer |
| `.github/workflows/check-repo.yml` | The check that every Nexlevr repo runs on each commit |
| `workflow-templates/` | The same check, offered under Actions in every Nexlevr repo |
| `.github/PULL_REQUEST_TEMPLATE.md` | The checklist for pull requests in every Nexlevr repo |
| `profile/README.md` | The page people see. Made by the script, never edited |
| `art/` | Fonts, the robot and the cards made for new repos |
| `CONTRIBUTING.md` | The same rule, written for people |

The scripts need only Python 3. In `repos.json`, an entry with `"sheet_only": true` shows on the hosted sheet but not on the organisation page. The [hosted master sheet](https://nexlevr.github.io/Nexlevr/repos/) reads `repos.json` directly. Its code is in [Nexlevr/repos](https://github.com/Nexlevr/Nexlevr/tree/main/repos).

## Style

- Plain words, short sentences, no totals such as "44 courses".
- Never list private repos, and never add secrets or private details.
- Credit the original author of every fork.
