# The league database

Everything on record about the redraft league since 2015, as plain CSV files. You can explore it at https://loec.miguelcortes.co.uk/data.html

The rules for changing it are in [`CLAUDE.md`](../CLAUDE.md). The shape of every table is declared once, in [`tools/db/schema.py`](../tools/db/schema.py). Files are written by `tools/db/store.py`, always in the same order and format, so that a change shows up as the lines that changed.

## Where it comes from

Every row has a `src`, which is explained in `sources.csv` and is one of three kinds: **recorded** (copied from Sleeper or a document of the time), **reconstructed** (worked out from recorded facts) or **told** (a member of the league said so). Anything known to be missing is in `gaps.csv` with the reason. ESPN has deleted the league, so 2015 to 2017 come from the league's own spreadsheets.

If the commissioner typed a score in, `points` is the official score and `sleeper_points` is what Sleeper had. The official one is used everywhere.

## Tables

<!-- tables -->

**`data/`**

| Table | What it holds |
|---|---|
| `managers` | Everybody who has run a team, and the two teams that nobody ran. |
| `owners` | Which Sleeper account is which manager. The key is scrambled, so it cannot be traced back to an account. |
| `players` | Every NFL player and defence that appears anywhere else in the database. |
| `seasons` | One row for each season. A season is live or final. |
| `champions` | Who won the title and the toilet bowl. |
| `notes` | Facts that no table can hold, such as something a member told us or a piece of NFL history. |
| `sources` | Where each row came from. |
| `gaps` | Everything we know to be missing, and why. Never fill one with a guess. |
| `corrections` | Every change made to a finished season or a hand-entered record. |
| `locks` | A fingerprint of every file of every finished season. |

**`data/seasons/<year>/`**

| Table | What it holds |
|---|---|
| `settings` | League settings, scoring rules, line-up slots and draft settings. |
| `teams` | The final regular-season table. Points are the sum of the games. Sleeper keeps its own totals, which it does not update when it corrects an old score, so they can differ by a few points. |
| `games` | Every match-up, with the official score. |
| `scores` | What each team scored each week. If the commissioner typed a score in, points has his and sleeper_points has the original. |
| `results` | Wins as marked in the spreadsheet, for years when the fixtures were not written down. |
| `standings` | The table part-way through a season, for years when the scores are lost. Place is within the division. |
| `weekly_ranks` | How many teams each team outscored that week, for years when the scores themselves are lost. |
| `lineups` | Every starter and bench player, every week. BN is the bench. A starting slot with no player was left empty. |
| `player_teams` | The NFL team of every player in a line-up, week by week. A player whose team that week is not certain is left out. |
| `draft` | When and how the draft was held. |
| `draft_picks` | Every pick, credited to the manager who held it. In 2018 Sleeper credited swapped picks to the manager they first belonged to. |
| `draft_board` | The ranking list used at the draft. |
| `transactions` | Every trade, waiver claim, free-agent move and commissioner move, including claims that failed. |
| `transaction_moves` | Players added and dropped in each transaction. |
| `transaction_picks` | Draft picks that changed hands. |
| `transaction_budget` | Waiver money that changed hands. |
| `traded_picks` | Who ended up holding each traded pick. |
| `brackets` | The playoff and consolation brackets. Advances is who went through, which in the toilet bowl is not always who scored more. |

**`data/nfl/<year>/`**

| Table | What it holds |
|---|---|
| `nfl_games` | The NFL schedule. |

**`data/nfl/<year>/<table>/<week>.csv`**

| Table | What it holds |
|---|---|
| `stats` | What every quarterback, running back, receiver, tight end, kicker and defence did in one NFL week. |
| `projections` | What Sleeper predicted for the same players. |

<!-- /tables -->

## Refreshing it

```bash
SLEEPER_LEAGUE_ID=... tools/refresh.sh
```

This reads the live season from Sleeper, locks any season that has finished, checks everything and rebuilds the site. It needs Python 3.12 or newer and nothing else, so it runs the same on GitHub (`.github/workflows/refresh.yml`) or at home. Run at home, commit and push afterwards only if it succeeded.

- On GitHub it runs every 15 minutes while NFL games are on, every 3 hours from Tuesday to Thursday, every 6 hours on other days in the season, and once a day out of season. `tools/due.py` works out when games are on.
- The league ID of any season will do. It is a secret: never write it to a file here.
- A week is `provisional` until Sleeper has finished scoring it. Provisional games count for nothing in the tables or the summary.
- If Sleeper changes a score after its week has finished, the new score is taken and the old one is logged in `corrections.csv`.
- A season is locked a week after its last NFL game, by adding a fingerprint of each of its files to `locks.csv`.
- If somebody new joins, it stops and asks who they are. Add them to `managers.csv` and `owners.csv`.
- `python3 tools/db/scrape.py --all` compares every finished season with Sleeper. It reports differences and changes nothing.

## Correcting a finished season

Only with the user's approval of the exact change.

1. Change the row.
2. Add a line to `corrections.csv`: date, file, row, column, old value, new value, reason, source, and who approved it.
3. Run `python3 tools/db/lock.py --correct <file> --reason "..."`.
4. Run the checks. They fail if a lock changed without a new line in `corrections.csv`, or if an old line there was altered.

Do the same, without step 3, to change or remove a row in `managers`, `owners`, `champions`, `notes`, `gaps`, or a finished season in `seasons`. New rows need no correction.

## Adding something new

For something Sleeper does not record, such as payouts, punishments or votes, add a table to `schema.py`, a source to `sources.csv`, and a check with its own case in `tools/db/test_check.py`. For another league, use a separate database of the same shape.
