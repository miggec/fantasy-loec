# The League of Extraordinary C——s

The history of our redraft league, 2015 to 2026, as twelve music-hall playbills. The home page links to This week, Historical record and Rules, and everything else is under League lore (`MAIN` and `LORE` in `tools/base.py`). Live at https://loec.miguelcortes.co.uk

The `.html` files are generated, so change `tools/` instead and run `python3 tools/build.py`.

| Path | What it is |
|---|---|
| `tools/p_*.py` | The text of each page |
| `tools/p_rules.py` | The Cuntstitution (league rules). Record every amendment in `LOG` |
| `tools/base.py`, `bill.css` | Shared pieces and styles |
| `tools/data.json` | Results, trades and keepers from Sleeper, up to week 15 of 2026, plus the ESPN years: tables for 2015 to 2017, weekly scoring ranks for 2015 and 2016, 2017 scores (with fixtures worked out from the results) and the 2015 draft |
| `tools/cast.js`, `tools/toon/` | The drawings. `node tools/render.js all <folder>` writes the portraits |
| `tools/scenes.js` | The wide scenes: `node tools/scenes.js <folder>` |
| `tools/share.js` | The chat previews |

`CLAUDE.md` has the rules for editing, including how to log a change to the Cuntstitution.

Search engines are kept out by `robots.txt` and a tag in each page.

Sister sites: [all leagues](https://fantasy.miguelcortes.co.uk) and [the dynasty league](https://dynasty.miguelcortes.co.uk). An affectionate parody, not affiliated with the NFL, its teams or Sleeper. The fonts are under the SIL Open Font Licence, included beside them.
