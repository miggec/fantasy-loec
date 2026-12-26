# The League of Extraordinary C——s

The history of our redraft league, 2018 to 2026, as ten music-hall playbills. Live at https://loec.miguelcortes.co.uk

The `.html` files are generated, so change `tools/` instead and run `python3 tools/build.py`.

| Path | What it is |
|---|---|
| `tools/p_*.py` | The text of each page |
| `tools/base.py`, `bill.css` | Shared pieces and styles |
| `tools/data.json` | Results, trades and keepers from Sleeper, up to week 15 of 2026 |
| `tools/cast.js`, `tools/toon/` | The drawings. `node tools/render.js all <folder>` writes the portraits |
| `tools/scenes.js` | The wide scenes: `node tools/scenes.js <folder>` |
| `tools/share.js` | The chat previews |

Search engines are kept out by `robots.txt` and a tag in each page.

Sister sites: [all leagues](https://fantasy.miguelcortes.co.uk) and [the dynasty league](https://dynasty.miguelcortes.co.uk). An affectionate parody, not affiliated with the NFL, its teams or Sleeper. The fonts are under the SIL Open Font Licence, included beside them.
