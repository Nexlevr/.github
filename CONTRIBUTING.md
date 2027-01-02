# The Nexlevr repo rule

**Every public Nexlevr repo must be in the [master sheet](https://nexlevr.github.io/Nexlevr/repos/).** This applies to people and to AI agents.

## When you add a repo

1. **Write a description.** One short, plain line. It becomes the text on the repo's card.
2. **Add one topic:** `learn`, `build` or `play`. It decides which section the repo goes in. With no topic, it goes under "Just added".
3. **Link back.** Put this at the end of the README:

   ```html
   <p align="center"><a href="https://github.com/Nexlevr"><img src="https://raw.githubusercontent.com/Nexlevr/Nexlevr-Assets/main/repos/section-all.webp" alt="See every Nexlevr repo" width="100%"></a></p>
   ```

That's all. The master sheet checks for new repos every hour, adds them, and gives each one a sticker and a card.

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
