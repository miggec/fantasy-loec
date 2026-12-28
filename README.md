# The League of Extraordinary C——s

The history of our redraft league, 2015 to 2026, as music-hall playbills. The home page is the News, and leads to This week, Last week and Archive. The other main pages are League, History and Lore. League leads to Overall standings, Season summaries, Manager profiles, the Trophy hall and Rules. History is the timeline, and leads to the records (Seasons, Drafts, Moves, Managers, Players, Ratings) and Data (`MAIN`, `COMM`, `LEAGUE`, `HIST` and `LORE` in `tools/base.py`). Live at https://loec.miguelcortes.co.uk

The `.html` files are generated, so change `tools/` instead and run `python3 tools/build.py`.

| Path | What it is |
|---|---|
| `tools/p_*.py` | The text of each page |
| `tools/p_rules.py` | The Cuntstitution (league rules). Record every amendment in `LOG` |
| `tools/trophies.py`, `tools/trophies.js`, `img/trophies/` | Who won every award, and the drawings of the trophies |
| `tools/ratings.py` | The four star ratings on the Manager profiles page and the figures behind them. The build writes `ratings.js` from it for the Ratings page, which is not kept in git |
| `tools/rooms.js`, `img/rooms/` | The managers’ rooms in the Trophy hall |
| `tools/base.py`, `bill.css` | Shared pieces and styles |
| `data/` | The database: every score, line-up, pick and move on record. See [`data/README.md`](data/README.md) |
| `tools/summary.py` | The words of the Season summaries page, each sentence tested against the database |
| `commentary/` | The weekly look-aheads and look-backs, and the list of addresses that must never break. See [`COMMENTARY.md`](COMMENTARY.md) |
| `tools/timeline.py`, `tools/props.js` | The timeline on the History page, and its small pictures |
| `tools/photos.js`, `img/news/` | Draws the photographs in the weekly newspaper |
| `tools/commentary.py`, `archive/` | Checks and saves an article, and the pages made from them |
| `tools/db/` | Reads Sleeper, checks and locks the database, and answers questions about it |
| `explore.js`, `explore.css`, `lib/` | The six pages of records under History, and the Data page. The build writes `db.js`, the list of files they read, which is not kept in git. `lib/` is [sql.js](https://github.com/sql-js/sql.js) 1.13.0 (MIT licence) |
| `tools/refresh.sh` | The daily job. `.github/workflows/refresh.yml` runs it on GitHub |
| `.github/workflows/publish.yml` | Checks everything, then publishes the site |
| `tools/cast.js`, `tools/toon/` | The drawings. `node tools/render.js all <folder>` writes the portraits |
| `tools/scenes.js` | The wide scenes: `node tools/scenes.js <folder>` |
| `tools/share.js`, `tools/preview.js` | The chat previews: one for each page, and one for each news article |
| `tools/whatsapp.py` | The WhatsApp message for a news article |

`CLAUDE.md` has the rules for editing, including how to log a change to the Cuntstitution.

Search engines are kept out by `robots.txt` and a tag in each page.

Sister sites: [all leagues](https://fantasy.miguelcortes.co.uk) and [the dynasty league](https://dynasty.miguelcortes.co.uk). An affectionate parody, not affiliated with the NFL, its teams or Sleeper. The fonts are under the SIL Open Font Licence, and Special Elite under the Apache Licence, all included beside them.
