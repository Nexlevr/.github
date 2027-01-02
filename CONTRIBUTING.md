# The Nexlevr repo rule

**Every public Nexlevr repo must be in the [master sheet](https://nexlevr.github.io/Nexlevr/repos/) and link to everything else.** This applies to people and to AI agents, in every repo.

## Where things live

| What | Where |
|---|---|
| Main website: services, work and contact | https://nexlevr.janeeshp.com |
| Courses, tasks, applying and submitting work | https://nexproof.janeeshp.com |
| Every repo | [The master sheet](https://nexlevr.github.io/Nexlevr/repos/) |

## When you add a repo

1. **Write a description** in the repo's settings. One short, plain line. It becomes the text on the repo's card.
2. **Add one topic:** `learn`, `build` or `play`. It decides which section the repo goes in. With no topic, it goes under "Just added".
3. **Connect it.** Open a terminal in the repo's folder, run this, then commit:

   ```bash
   curl -sL https://raw.githubusercontent.com/Nexlevr/.github/main/scripts/connect.py | python3 -
   ```

   It adds the rule for AI agents, the links at the end of the README and the check. Your own text stays as it is. No terminal? Ask your AI assistant: "Connect this repo to Nexlevr, using the rule in github.com/Nexlevr/.github".

## When you commit to a repo

- If its name, purpose or live link changed, update its entry in the master sheet too.
- For Nexlevr and its services, link to the main website. For courses, tasks, applying or submitting, link to NexProof.

## What happens by itself

- **New repos join the sheet**, usually within the hour, with their own sticker and card.
- **A check runs on every commit.** It fails if the repo is not in the sheet or lost its rule or links, and it says how to fix it.
- **Anything unfinished is listed in one issue** called [Repos to connect](https://github.com/Nexlevr/.github/issues). It closes when everything is done.

## To add it right away, or change its card

Edit [repos.json](https://github.com/Nexlevr/.github/blob/main/repos.json), the master sheet itself. Each repo is one entry:

| Field | What to write |
|---|---|
| `title` | A short name |
| `what` | What it does, in a few words |
| `section` | `learn`, `build`, `play`, `open-source` or `new` |
| `link` | The repo's address |
| `live` | The live site, if there is one |
| `sticker` | The repo's sticker on the hosted page. Use a name from [Nexlevr-Assets/stickers](https://github.com/Nexlevr/Nexlevr-Assets/tree/main/stickers), without `.webp`. A new repo gets one by itself |
| `art` | A card picture. Leave the one that was made for you, or use your own |

Save it and the page rebuilds itself. You can also [run the update by hand](https://github.com/Nexlevr/.github/actions/workflows/sync.yml).

## Good to know

- Private repos are never listed.
- Renamed repos are followed, and deleted ones are taken off.
- Don't edit `profile/README.md`. It is made from `repos.json`, so your change would be lost.
- Use plain words and short sentences. Don't add totals, such as how many courses there are.
- For a fork, always credit the original author.
