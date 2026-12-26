# Writing the weekly commentary

Two articles a week during the season. Nothing is written out of season.

| Article | When | Page |
|---|---|---|
| Look-back | Tuesday, after the Monday night game | Last week |
| Look-ahead | Wednesday, before the next games | This week |

Every article also gets a page of its own in the archive, and that address never changes.

## The job, step by step

Run this on Tuesdays and Wednesdays from September to January. It is safe to run at any time: it only writes what is due.

1. Start from the latest `main` (`git pull --ff-only`). Read `CLAUDE.md`. Its rules apply here too.
2. Refresh the data, so that you are not writing from old scores. The league ID is a secret, so only GitHub can do it:
   ```bash
   gh api -X POST repos/miggec/fantasy-loec/actions/workflows/refresh.yml/dispatches -f ref=main
   ```
   Wait for that run to finish (`gh api "repos/miggec/fantasy-loec/actions/workflows/refresh.yml/runs?per_page=1"`), then pull again. If it fails, look at why. Never write from data you know to be out of date.
3. Ask what is due:
   ```bash
   python3 tools/commentary.py due
   ```
   - `nothing`: stop. Change nothing. This is normal out of season and after the final's look-back.
   - `write <year> <week> back` or `ahead`: write it, as below. Do the look-back first if both are due.
   - `back, once the results are in`: the last game has not been counted yet. Refresh again after an hour, up to three times, then leave it for the next run.
   - `correct …`: the NFL has changed a score since a look-back was saved. Update what it affects and save it with `--correct "The NFL changed …"`.
4. Write `commentary/<year>/<week>-back.py` or `-ahead.py`. A look-back is a newspaper front page: see “The look-back is a newspaper” below, and draw its photographs before step 5. A look-ahead is a fight promo: see “The look-ahead is a fight promo”.
5. Check it and save it:
   ```bash
   python3 tools/commentary.py write <year> <week> back
   ```
   It refuses anything that is untrue, untested or missing. Fix the sentence. Never loosen a test, and never edit the saved `.json`.
6. Build the site, take screenshots of the page at 1280 and 390 pixels wide, and look at them. Read it once as a member of the league would. Is it funny? Would they send it to somebody?
7. Run every check in `CLAUDE.md`. **Do not push yet.** Send the user the draft in the chat (for a look-back, the screenshots) and ask whether to publish it.
8. When they say yes, make any changes they asked for (delete the unpublished `.json` and write it again), commit, `git pull --rebase`, push to `main`, and make sure the site has published and the new page opens. Then send the links to the new archive pages.

## What to write

- Every sentence is `say('text with {calculations}', 'test')`, exactly as on the Summaries page. The helpers are in `tools/db/league.py`. If you need a new one, add it there.
- **Test the claim itself.** Before you write that a game decided something, work out what would have happened if it had gone the other way, tie-breaks included.
- Plain, factual British English. Say what happened and let it be funny by itself. A look-back’s headlines are puns and wordplay. Everywhere else, no puns, slogans, hype, rhetorical questions or “not just X but Y”. No sentence that could be about any game.
- First names only. Tease people about their line-ups and nothing else.
- A stat correction or a late waiver after the article is saved does not need a rewrite, unless it makes something in it untrue.

### The look-ahead is a fight promo

“This week” sells the games. Its only purpose is to make people want to watch them. It is about rivalries, runs, revenge and what a win would mean. Copy the shape of `commentary/2026/16-ahead.py`.

**What to write about**

- **What a win does.** It levels the series, ends a run, puts somebody in his second final, knocks out the champion. Put this first.
- **The history between the two.** Who leads, who won the one that mattered, who has not beaten whom since when.
- **Runs and revenge.** What each has done since they last met, and who ended whose run.
- **The one player who is carrying a team**, named, with one figure at most, such as his average for each start since a turning point.
- **The biggest story of the season**, at the top of the page. In 2026 it was the first manager to win three titles, for as long as Miguel or Phil could still do it. Find it before you write anything else, and say where it stands every week until it is settled.

**What never to write about**

- The scores of old games, or how many points a team scored or averages. “166.22 to 122.86” is dull. “Phil won” is enough.
- Who was started, benched or left out, empty slots, what a better line-up would have scored, or what a keeper cost. That is for the look-back.
- A list of facts with no story in it.

| Dull | Good |
|---|---|
| He has won five of their nine. The last was in week 9, 166.22 to 122.86, and he did it with nobody in his defence slot. The Chiefs were on his bench with 22.5. | Phil leads the series 5–4. A win for Nelms levels it, and puts him in his second final. |
| Won six in a row, scoring more than 165 in five of them. Gibbs averages 27.2 a start. Keeping him cost a first-round pick. | Phil beat Nelms in week 9. Nelms has won all six games since, with star running back Jahmyr Gibbs averaging 32.4 points a start. |

If a figure goes with a stretch of games, work it out for those games (`per_start`), not for the season. Series are counted from 2017, as on the Rivals page (`series`). The program refuses scores, benches and line-ups, and anything over 55 words.

**The playoffs: “Tale of the tape”**

This is the standard design for every playoff week, the final included. The semi-finals are stacked one above the other, never behind buttons. The page draws the managers in boxing gloves and works out the tape by itself. You write:

- `TITLE`, and a `LEAD` of one short sentence.
- `STORY`: the biggest story, a title and two or three sentences.
- `GAMES`: every game of the week. A semi-final or final is `bout(name, rnd(figure, corner, title, text), …)` with three to five rounds. `corner` is the manager the round favours, and the higher seed goes first in the pair. A toilet bowl game is `bout(name, text)`, one to three sentences.
- `CIRCLE` and `CIRCLE_TEXT`, only when three of the teams left have each beaten the next one more often than not. The page calls it “Rock, paper, scissors”.
- `MORE`, if it is worth it: up to three short pieces of `(title, paragraphs)`.

**The regular season**

The design is waiting for the user to approve it. Ask before writing the first one of the season.

What the user has already asked for:

- The top of the page is the game, or two games, that could change the playoffs the most, or that have the best history. It is not first against second by default: if both are already through, that game goes lower down.
- Every manager shows his place now, and the best and worst place he could finish in if he wins and if he loses, with every other game going his way or against him.
- Say what each result does to the race, and tie it to the story between the two.

### The look-back is a newspaper

“Last week” is the front page of *The Cuntish Gazette*. Its only purpose is to entertain the league. The page makes its own masthead, date, issue number, results and table. You write the stories and take the photographs. Copy the shape of `commentary/2026/15-back.py` and `commentary/2026/15-photos.js`.

**What goes on the page**

| Part | How many | Length |
|---|---|---|
| `size='main'`: the splash, with a photograph, a `kicker` and a `deck` (the line under the headline) | 1, first in the list. `TITLE` is its headline | 90 to 200 words |
| `size='second'`: with a `kicker`, a `deck` and usually a photograph | 2 or 3 | 60 to 130 words |
| No size: the small stories, in narrow columns, each with a `deck` | 2 or 3, one with a photograph | 30 to 80 words |
| `BRIEFS`: a sentence or two each | 2 to 4 | |
| `ADS`: small ads, each a joke about something that happened that week | 2 or 3 | |

`pair` is the game a story belongs to. Each game can have one story. Every score is on the page anyway.

**What is a story**

- **It happened this week, or in the last two or three.** A story may look back a few weeks to explain itself. It is never a recap of the season, a run of results, a team’s record or the order in which games were won and lost. The program refuses a story that gives a team’s record.
- News is something somebody did: a man sold and faced three days later, a winner left on the bench, a player hired and fired in a fortnight, a silly bid, an empty place in a line-up, a backup who beat a star, a kicker who missed.
- To find it, look at each game’s benches and what a swap would have done, every signing, sacking and failed bid since the last issue with its day, players who faced a team that had dropped them, starters who did not play, and the NFL’s own figures for odd things. `swap`, `idle`, `losing_bids`, `failed`, `held`, `dropped`, `got`, `on_day`, `weekday` and `stat` in `tools/db/league.py` are there for this.
- Lead with the funniest thing that is also easy to explain, not the biggest game. If you cannot explain it in one short deck, it is not the lead.
- Read the last two issues. Do not run the same joke or the same victim on the front page twice in a row.

**How to write it**

- Like a news reporter. The first sentence says who did what, and when. The most important facts come next and the background last. Short sentences, short paragraphs, past tense, named days.
- **Headlines are tabloid headlines: short, clever and gripping. Never a summary of the story.** Two to four words is best. The splash may have 24 characters and the others 32, and the program refuses more. Work a pun, a double meaning, a twisted saying, a song or a film title out of the player’s name, the manager’s name or what happened. “Colonel Blunder” for a bad buy called Sanders, “Bench pressed” for a man left on the bench, “No love lost” when Loveland did not turn up and nobody missed him.
  - Write at least ten for each story and keep the best. If it would fit any other week, or needs explaining, it is not good enough. If it makes somebody groan, it is.
  - Do not use the same pun, or the same kind of pun, twice in an issue. Look at the last four issues and do not repeat one of theirs.
  - British references are best, since the readers are British. Tease the line-up, never the person. Nothing about race, religion, looks, injuries or anyone’s private life.
  - The `deck` underneath does the opposite job. In one plain line it says who did what. Every story has one.
  - Briefs and small ads get the same kind of headline.
- Keep a straight face. The joke is that it is reported seriously. A dry last line is welcome.
- Everything in it is true and tested, as everywhere else on the site. Never invent a quotation, a source, a motive or an event. Captions may joke about the drawing.
- Few numbers: one or two in a paragraph, and only where they are the point.

**The photographs**

They are drawn with the league’s cartoon cast and made to look as if a paparazzo took them: caught off guard, at night, through leaves or a window, with flash, grain, a date stamp, and a red ring or an arrow from the picture desk.

1. Write `commentary/<year>/<week>-photos.js`. `tools/photos.js` explains the kit: places, people, players from behind or under a coat, props, things in the way of the lens, and marks. Add to the kit when a story needs a new place or prop. Do not use the same place for the lead two weeks running.
2. `node tools/photos.js <year> <week>` writes them to `img/news/`. It needs Playwright and Pillow.
3. Look at every one. Faces must be clear of rings, tags, leaves and window bars, and the joke must be plain without the caption.
4. Managers are always the cartoons. NFL players are only seen from behind or covered up, never by their faces. No real photographs.
5. Every photograph needs an `alt`, which says what is in the picture, and a `caption`.

## The archive

- A published photograph in `img/news/` is never deleted.
- The `.json` file is the published article, and pages are built from it alone. An old article keeps saying what it said that week.
- A saved article is never deleted, moved or quietly rewritten. To correct a mistake, change the `.py` and run `write` with `--correct "why"`. The page keeps its address and its date, and shows a note.
- The rules on addresses are in `CLAUDE.md`, under “Addresses never break”. `tools/commentary.py check` enforces them, `tools/test_commentary.py` tests that it does, and GitHub publishes nothing if either fails.
