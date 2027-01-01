# Working on this site

## The database comes first

`data/` is the record of the league and the only source of facts for this site. Read `data/README.md` before touching it. These rules have no exceptions:

1. **Never type a figure into a page.** If the site needs a fact, get it from `data/` through `tools/db/league.py`. If it is not in the database, it does not go on the site.
2. **Never guess.** If something is unknown, leave it blank and say why in `data/gaps.csv`. Never estimate, average or infer a value to fill a hole. A value worked out from others needs its own source marked `reconstructed`.
3. **Never edit a file in `data/` by hand to make a page or a check come out right.** Sleeper's tables are written only by `tools/db/scrape.py`.
4. **Finished seasons are locked.** Change one only when the user has approved that exact change, and follow "Correcting a finished season" in `data/README.md`.
5. **Hand-entered records change only when the user says so**, each with a source, and with a line in `data/corrections.csv` if a row that is already there changes.
6. **Never weaken, skip or delete a check to get something published.** If a check is wrong, tell the user and agree the change first. Add a case to `tools/db/test_check.py` for every new check.
7. **This repository is public.** No surnames (except in the name of the Rob Rampton Memorial Trophy, which the user chose), Sleeper league or account IDs or email addresses anywhere, and no team names, player nicknames or league messages in the database. The league ID lives only in the `SLEEPER_LEAGUE_ID` secret.

Before every commit, all of these must pass. GitHub runs them again and publishes nothing if one fails:

```bash
python3 tools/db/check.py && python3 tools/db/test_check.py && python3 tools/build.py && python3 tools/test_commentary.py
```

## Writing on the Season summaries page (`tools/summary.py`)

Every sentence is `say('text with {calculations}', 'test', 'test')`, as explained at the top of `tools/db/prose.py`. A figure goes in curly brackets. Every other claim (who, what, first, only, most, never) needs a test that would fail if it were untrue. A test must check the claim itself, not something near it. A joke or an opinion can stand alone if it claims nothing.

If a sentence stops being true, rewrite the sentence. Never change the data or loosen the test. A fact that Sleeper cannot know, such as an NFL award, goes in `data/notes.csv` with a source and is tested with `note('…')`.

A season that is not in `tools/summary.py` yet still gets its title, bracket and table. Offer to write it up when there is something to say. In the playoffs the current season’s story is updated every week with the Gazette, which cannot be saved without it (`TOLD`, and “The season’s story in the playoffs” in `COMMENTARY.md`).

The `.html` files are generated. Edit `tools/p_*.py` and run `python3 tools/build.py`. See `README.md` for what each file does.

## Changing the Cuntstitution (`tools/p_rules.py`)

Whenever a rule is rephrased, replaced, corrected or removed, however small the change:

1. Add an entry to `LOG` under the current year, saying what changed and why.
2. **Quote the old wording in full** with `was('…')`, copied word for word from the rule as it stood, with its clause number. A reader must be able to tell exactly what was removed or changed without looking anywhere else. A summary such as "the review period is removed" is not enough.
3. For a rephrased rule, make sure the new wording is in the rule itself and link to it with `ref()`.
4. People share links to single clauses (the copy icon beside each one), and the address is the clause's number. Moving a clause breaks them, so add new clauses at the end of a list.
5. If later clauses move up or down a letter, say so, and fix every `ref()` that points to them.

Never delete or rewrite older `LOG` entries. Never change a rule unless the user asks: if it disagrees with Sleeper, tell them.

The only text to leave out of a quote is private detail (surnames, Sleeper links or IDs). Put a description in square brackets in its place.

## Explanations go in tooltips

Never put a paragraph on a page to explain how something is counted, what a column means, where data comes from or what is missing. Put it in a tooltip next to the thing it explains, with `tip('…')` from `tools/base.py`. The visible page is for results and stories. A colour key or a label of a few words is fine. The one exception is an award that does not go back to the league's first season: its window says so in the open, with the reason (`SINCE` in `tools/awards.py` and `tools/statues.py`).

## Pages

The main pages are News, League, History and Lore. News is the home page (`index.html`; `commentary.html` sends people there) and leads to This week, Last week and Archive. League (`league.html`) leads to Overall standings (`standings.html`), Season summaries (`seasons.html`), Manager profiles (`managers.html`, once `cast.html`), the Trophy hall (`trophies.html`) and Rules, in that order. History (`history.html`) is the timeline, and leads to six pages of records, Seasons, Drafts, Moves, Managers, Players and Ratings (`history-seasons.html` and so on), and to Data (`data.html`), which has Tables, Ask and Sources. All seven are drawn by `explore.js`; `OF` in it says which addresses belong to which page. Season summaries, Manager profiles and Lore’s Draft stories (`drafts.html`) tell the story, and History’s Seasons, Managers and Drafts have the records. “The Data page” in these notes means any of the seven. Everything else goes under Lore, with the ghost always last. The lists are `MAIN`, `COMM`, `LEAGUE`, `HIST` and `LORE` in `tools/base.py`. Every page shows all of them as index tabs on the left side of a manila folder, with the open page’s tab joined to its sheet. Below 900px that list gives way to `.tabs4`, four tabs that stay at the top while the page scrolls, and `.strip`, a row of the pages under the current one, which slides sideways if it is too long. The tabs cover the top 50px, so anything else that sticks or scrolls into view on a phone must allow for `--top`. The sheet is a CSS container: size things inside it with `cqw` and `@container`, never `vw` and `@media`, because the folder takes up part of the window. The home page shows the top two stories from This week and from Last week, above the picture of the champion. They come from the newest saved articles and change by themselves.

## The gold pips

A manager’s name that stands alone (a heading, a name plate, a caption) is followed by one gold pip for each championship. A name in a sentence or a table never is, and the newspaper has none at all. `page()` adds them (`tools/pips.py`), so never type them. They show today’s titles everywhere except on the Season summaries page, which shows how many he had at the time. The records, Data and Rivals write names in the browser, and a small script does the same there.

## The look of the Season summaries page (`tools/p_seasons.py`, `tools/seasons.css`)

The table at the top has a face for the champion only; everything else in it is text. Each season then has a prize-giving (champion, league shield and toilet bowl on the steps, everyone else who won something in a row underneath), the bracket, the story and the final table. All seasons are on one long page, the latest first (the table and the row of years too), with a row of years that stays on the screen.

- **Everything is as it stood at the time.** The bracket shows the gold pips each man had before that year’s final. The champion’s place and the prizes include that year’s title. `<!--pips 2015-->` in a page does this (see `tools/pips.py`).
- A record trophy appears in each season it was set, extended or matched (`records_of()` in `tools/trophies.py`), not only with whoever has it now.
- The belt and Prevented George go on the bracket, beside the medal or the cup, if they were won in the playoffs (`in_playoffs()`). If not, they go in the row under the steps.
- A match page (`game()` in `explore.js`) is laid out like Sleeper’s: the two teams face to face, points either side of the position, the forecast smaller and paler underneath. NFL teams come from `player_teams`, the team he was on that week, never from `players`, which has only his team today.
- On the bracket, a face or a name plate opens that game on the Data page. The playoffs of 2015 to 2017 have no games on record, so theirs do not.
- On the bracket, awards always hang in a row under the name plate, never on top of a face. If the champion has three, the cup goes in the middle.

## The Manager profiles page (`tools/p_managers.py`)

Every sentence is a `say()`, as on the Season summaries page. The page talks about the live season, so a fact whose test fails is left off the page, and the build prints `LEFT OUT, no longer true`. Rewrite that fact when you see it. A mistake in a test still stops the build. Team names cannot be tested, because the database leaves them out on purpose: never add a claim to them. Each profile ends with a link to that manager on the Data page. The copy icon beside each name is `link()` from `tools/base.py`, the same one as in the Cuntstitution.

Under a current manager’s stars, `ties()` shows his favourite player (on his team for the most weeks since 2018, bench included) and his nemesis (the current manager he wins the smallest share of games against, since 2017). Both are worked out by `favourite()` and `nemesis()` in `tools/db/league.py`, so they need no upkeep. The nemesis opens Rivals with the two of them picked: `rivals.html#<manager>-v-<manager>`, in lower case. Keep that address working.

## The star ratings (`tools/ratings.py`)

Under each current manager’s name are four ratings out of five: Preseason, Gameday, Waivers and Trading. Each opens `history-ratings.html#/rating/<which>/<manager>`, with everyone’s place and every figure it is based on (`rating()` in `explore.js`). The manager in the address only sets the Manager drop-down: the table under it always holds everyone, never a list cut down to him. The words on these pages say “the manager” and not “he” where that is natural. The user chose how each is worked out, so ask before changing one:

- **Preseason** starts from the squad in Week 1, not the draft, because some managers sign a kicker or a defence afterwards. Keepers count.
- **Gameday** is his share of the points his best line-up would have scored, against that season’s average.
- **Waivers** is a rate, not a count: every start by a pick-up, for as long as he is kept, against the median of the other starters at the same position that week. Whoever was signed before Week 1 belongs to Preseason and does not count.
- **Trading** counts good and bad trades per season, never points in all, because one trade would decide it. Each side of a trade is judged alone, by replaying the line-ups he really set as if it had never happened (`without()`): three points a week either way is good or bad. Comparing the two sides’ points, or hits as in Waivers, was tried and dropped, because neither knows what a position is worth to his own team. A traded draft pick counts as the player it became (`pick()`). Games won are shown and do not count. `#/rating/trading/<manager>/<trade>` has one side week by week. The Trades page links there: `rated=` on a story gives the days its trades were agreed, and the build stops if there was none that day.
- **The curve** goes by place, so that not everyone is average. Anyone level gets the same stars. Nobody is rated on trading until he has made three trades.

A season counts once its regular season is over.

## Player pages on the Data page (`player()` in `explore.js`)

Each starts with a bulleted list of facts, a line each, with a small portrait beside every manager’s name, worked out in the browser by `facts()`, so they need no upkeep: closest bond (who has started him most), championships (finals won by a team he was on that week, on the bench too), best game, best benched (his best score on the bench), favourite victim (highest average against, at least four games) and his teams’ record when he started. The user found cards with faces too big, so keep new facts to a line. A fact with nothing to show is left out. All begin in 2018, the first season with line-ups, and the last four count finished games only. The “?” beside each says what counts.

## The Trophy hall (`tools/p_trophies.py`)

The hall is a house cut open. Every manager has a room, drawn in `tools/rooms.js`, with everything he has won on the shelves. Rooms go in order of titles, then finals, then playoff appearances, and anyone who has left is in the cellar. The champion celebrates in his room and has the flag on the roof. Tapping an award, at the top or on a shelf, opens its window, which works as that award’s own page: how it is won, stories, and who has won it when. The address changes with it (`trophies.html#belt`), so it can be shared, and Back closes it. The awards are listed at the top in three rows: unique trophies, annual trophies, and medals and consolation prizes. The “?” above the house explains the order of the rooms. All of it changes by itself.

There are three kinds of trophy in `tools/trophies.py`, all worked out from the database. `AWARDS` are won once a season and kept: the championship, the league shield, the toilet bowl and three medals: most points, the biggest win of the season (Unnecessary Roughness), and Prevented George. That one looks like the Medal of Honor and goes to whoever beats George in the playoffs. If he misses them, it goes to the last man to beat him by the week he could no longer finish in the top four (`kept_out()`). `MEDALS` go to several managers each season: silver for reaching the final (the champion too), bronze for making the playoffs, and the Calvin Johnson Award for Almost Winning for every defeat by a yard or less (`near()`: 0.1 points, or George’s one point in 2015, when points were whole). That last one is a consolation prize, not a trophy, and stands on the floor with the statuettes (`FLOOR`). `RECORDS` move to whoever holds them now, with a copy for everyone if it is a tie: the Rob Rampton Memorial Trophy (the most total points in a regular season; the user tried points per game and chose the total), the championship belt (beat the holder in any game and it is yours), most playoff wins, highest score (called “Giving him the business”) and longest win streak. `python3 tools/trophies.py <year> <week>` lists what changed hands, and the Gazette has to report changes to the records (see `COMMENTARY.md`), which also has to cover the draft in week 1 and the trade deadline (`tools/occasions.py`). `LESSER` lists the medals and consolation prizes. They are always smaller than the trophies and kept apart from them: on a thin rail under the shelves, with one of each kind and a count (“×8”) if he has several, after a line on the Manager profiles page, and in their own row of switches. The Rob Rampton Memorial Trophy is “a highly exclusive honour”, never “the most coveted”. It is always first and a little bigger and grander than the championship itself, but only a little: no banner, glow or sunburst. Use its full name; it is the only place a surname appears. Only the championship cup is gold with handles, so keep new trophies unlike it. The trophy for most playoff wins is a victory bell, and the user does not want it to look like the Lombardi Trophy. Each trophy has one drawing in `tools/trophies.js` in each manager’s colours. To add an award:

1. Draw it, run `node tools/trophies.js <folder>`, and save the pictures as `img/trophies/<award>-<manager>.webp`.
2. Add its line to `AWARDS` or `MEDALS` (and what somebody did to win it to `story()`) or to `RECORDS` (and how to recognise a story about it to `NEWS`), and its key to `ORDER`. The last thing on its line goes in the “?” beside its winners, and says only what is lost or in doubt.
3. Write its window in `tools/awards.py`: how it is won, then two or three stories. Every sentence is a `say()`. One that stops being true is left out and the build prints `LEFT OUT`, so word it to last: “was the first to”, not “is the only one”.
4. Add `trophies.html#<award>` to `commentary/addresses.txt`.

The statuettes are consolation prizes too, listed with the medals at the top of the hall and never as a separate kind of award. The Calvin Johnson Award is one, kept for good by everyone who gets one. The rest are in `tools/statues.py`: there is one of each, or a copy each for a tie. They stand on the floor of the holder's room and are drawn in `tools/statues.js`, one for everybody, so when one changes hands it moves to the other room by itself. Do not draw them into the rooms. The Manager profiles page shows them after the medals. They count from 2020, the first season with ten teams, except that the two trades go back to 2018. The worst draft starts in 2022, when the draft went from 17 rounds to 19, and puts every season's teams into today's line-up, superflex included, because the user wants the old two-quarterback seasons compared. Defences count. The tooltip always says who is closest. This Guy Sucks! has the points drawn on it, so draw it again if the record changes. `python3 tools/statues.py` says who has what: when writing the Gazette, compare it with the published hall and report any that have moved.

If someone joins, draw a full set of trophies and statuettes and a room for him (`node tools/rooms.js <folder>`, saved in `img/rooms/`). If someone leaves, move him to `GONE`.

## Links to games

Wherever the site mentions a game, part of the mention links to the game's page in the data. This goes for every page: trophies, managers, summaries, Lore, News.

- In a `say()`, `{score(…)}`, `{margin(…)}` and `{pts(…)}` link by themselves. For anything else write `<<the words|season, week, "a manager who played in it">>`, as in `<<lost to Miguel|2022,15,"Phil">>`.
- On pages that are not made of `say()`, write the same without quotes: `<<week 6, 2019|2019,6,Aaron>>`. `page()` turns it into the link.
- Link a few words, not a whole sentence, and each game once in a paragraph or story. Headings, picture captions and tooltips are plain text. A tooltip about one game gets `data-go="history-seasons.html#/game/…"` on its button instead, which adds “See the game” to it.
- The build stops if there is no such game on record, or if a figure in the linked words is not from it. The games of 2015, the playoffs of 2016 and 2017 and all of 2016 but two games have no page, so they get no link.

## Links to players

Every mention of an NFL player links to his page in the data, once in a paragraph, list item or table cell. `page()` does it (`tools/db/players.py`), so nothing is typed: a full name, a surname if the full name is anywhere on the page, and a defence (“the Green Bay defence”). Two receivers called only “Lamb and St. Brown” need `<<Lamb|"CeeDee Lamb">>` in a `say()`, or `<<Lamb|CeeDee Lamb>>` elsewhere, and the build stops if there is no such player. In an article (look-ahead or look-back) each player links only once, at the first mention of his full name, and surnames after that stay plain. Page titles, newspaper headlines, captions, buttons and tooltips stay plain, and so does the Calvin Johnson Award.

**Every table that lists players gives their positions.** On the Data page that is a Position column beside the name, or `plp()` where one cell holds several players. On every other page `positions()` in `tools/db/players.py` adds it after each linked player in a table, except in a cell that is a sentence, so nothing is typed.

## Links to awards

Every mention of an award by name links to its window in the Trophy hall, once in a paragraph, list item or table cell, and once in an article. `page()` does it (`tools/db/honours.py`), so nothing is typed, and a new award links as soon as it is in `tools/trophies.py` or `tools/statues.py`. Names that are ordinary words too (“the championship”, “the toilet bowl”) do not link by themselves. For those, and for other words, write `<<seven playoff wins|"Most playoff wins">>`. The prizes on the Season summaries page have “About the award” in their tooltip (`data-about`).

## Automatic substitutes

Sleeper does not say who has a substitute until the week is settled, usually on Tuesday morning. Until then its line-up and its total both leave his points out, so comparing them shows nothing (checked at every refresh of week 16, 2026). While a game is in progress, `subs()` in `explore.js` says under the score which starters did not play and the most a substitute could add. The refresh prints “fields not used”: the names, never the values, of whatever Sleeper sends that `scrape.py` does not read. If one ever looks like substitutes, read it and make the live score exact.

## News and the archive

[`COMMENTARY.md`](COMMENTARY.md) says how the weekly look-ahead and look-back are written and published. Read it before touching anything in `commentary/` or `archive/`.

## The belt page (`tools/p_belt.py`)

The journey of the championship belt is drawn from `trophies.belt()` every time the site is built, so it needs no upkeep. Nothing on it is typed in.

## One yard (`tools/p_yard.py`)

How George lost the 2015 semi-final by one point, and why the league counts decimals. George told us (`semi-final-2015` and `decimals-2016` in `data/notes.csv`), and the 19-yard catch is in `data/nfl/2015`. Twenty yards would have made the game level, not won it, and nobody has said who would have gone through, so never write that it cost him the game or the title. The list of games won by less than a point keeps itself up to date.

## The picture on the home page

It shows the reigning champion on stage with the rest of the league in front, and it changes by itself when a final has been decided. There is one drawing for each manager, `img/s-champion-<manager>.webp`. If someone joins, leaves or gets a new look, add them to `TEN` in `tools/scenes.js` and draw the whole set again, so that nobody is missing from the picture. The link previews use `s-stage.webp`, which has everyone and no champion.

## The timeline

The timeline is the History page. It is in `tools/timeline.py`. Each year reads in order: the year, what happened, then the champion, who appears by himself. Add a moment only when the league agrees that it was one, with a test that proves it, and word it so that it stays true in later years (“nobody had scored more”, not “the highest ever”). The small pictures come from `tools/props.js`. ESPN’s settings for the first three seasons are gone. The scoring of 2015 is on record again because a member said it was ESPN’s standard, in whole points (`espn-standard` in `data/sources.csv`), but half PPR in 2016 and two quarterbacks in 2017 are only marked as worked out, not recorded.

## Addresses never break

People share links to these pages, and the Data pages link to the archive. These rules have no exceptions:

1. **An address that has been published keeps working for good.** Every one is listed in `commentary/addresses.txt`. Lines are only ever added to it, and the build fails if a listed address, or the place after its `#`, stops working.
2. **If a page has to move, leave a redirect** at the old address with `moved('old.html','new.html')` from `tools/base.py`, keep every place after the `#` working at the new one, and add the new address to the list. Never delete a redirect.
3. **When you add a page, add its address to the list** in the same commit.
4. Archive addresses are `archive/<year>-week-<week>-look-ahead.html` and `…-look-back.html`, and each game's place on the page is the two managers in alphabetical order, as in `#ben-v-miguel`. `tools/commentary.py` makes both. Never change that pattern, the manager keys it uses, or the `#/season`, `#/drafts`, `#/draft`, `#/moves`, `#/week`, `#/game`, `#/manager`, `#/player` and `#/rating` addresses. They were all on `data.html` until December 2026, so it still sends each one to the page that has it now.
5. The Data pages find the commentary on a week by themselves. Never type a link to an archived article: use `address()` and `anchor()` in `tools/commentary.py`.

## Figures

In a sentence, every figure has its unit, every time: “scored 11.2 points”, never “scored 11.2”. Only a result (159.86–114.46) and a figure on its own, as in a table, go without. `say` refuses a score with no unit, but pages with plain text (Trades, Drafts, Records, The money, The ghost, Rivals) are not checked, so take care there.

- On History, Overall standings and Season summaries, every figure and claim is worked out or tested against the database. See below.
- The Lore pages still have figures typed in by hand. Check each one with `tools/db/league.py` before you change it, and use `say()` for anything new.
- Use totals for things that are won: titles, finals, playoff wins, playoffs reached, toilet bowls. Use rates for everything week to week (win %, points per game, best and worst weeks), because managers joined in different years.
- Count “playoff appearances”, never “playoffs” (“eight playoff appearances”, not “eight playoffs”). “Made the playoffs” is fine.
- Write “points per game”, not “points a game”.
- In a comparison table, highlight both the highest and the lowest figure in each column. Past league members are hidden, and left out of the highest and lowest, unless the reader turns on “Show past league members”.
- The playoffs have been the top four of the table every year since 2015, including the six-team season.
- The champions of 2015 (Rosen), 2016 (Rob) and 2017 (Phil) are confirmed by a member. ESPN's brackets are gone, so the semi-finals come from the seeding.
- 2015 comes from the spreadsheet and a screenshot of ESPN's final standings (`espn-2016-01-04`): Rosen beat Miguel in the final, after beating George and with Miguel beating Phil in the semi-finals. George beat Phil for third and Aaron beat Rob for fifth. The season's points are known and are whole numbers; the weekly scores and the fixtures are lost. Games for third and fifth never count as playoff wins.
- In 2016 Phil beat Aaron in the semi-final and lost the final to Rob, both confirmed by a member. Rob went from last to first: he was fifth in the 2015 table, but lost the game for fifth place and so finished sixth of six.
- Toilet bowl: until 2020 the losers went through on Sleeper, and since 2021 the winners have. Whoever comes out of it gets the first pick of the next draft. There is no known toilet bowl before 2018.
