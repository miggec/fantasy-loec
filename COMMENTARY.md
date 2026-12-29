# Writing the weekly commentary

Two articles a week during the season. Nothing is written out of season.

| Article | When | Page |
|---|---|---|
| Look-back | Tuesday, 8am London time, after the Monday night game | Last week |
| Look-ahead | Thursday, 6pm London time, before the night’s game | This week |

Every article also gets a page of its own in the archive, and that address never changes.

The home page shows the top two stories of the newest look-ahead and the newest look-back: the two main events, and the splash with the first `second` story. It changes by itself, so look at it too before you send the draft.

## The job, step by step

If the NFL has started by Thursday at 6pm (a Wednesday game, Thanksgiving or Christmas), the look-ahead is due on the Tuesday instead. `due` works that out.

Run this on Tuesdays and Thursdays from September to January. It is safe to run at any time: it only writes what is due.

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
   Then, on a look-back, ask what happened to the trophies, even if nothing else is due:
   ```bash
   python3 tools/trophies.py <year> <week>
   ```
   and what the time of year brings (see “The draft, the deadline and the byes”):
   ```bash
   python3 tools/occasions.py <year> <week>
   ```
   The Trophy hall moves the trophies by itself when the data is refreshed. Tell the user in the chat who won or lost what. If the hall disagrees with this list, find out why before you publish anything.
   In the playoffs, bring the season’s story on the Season summaries page up to date first (see “The season’s story in the playoffs”).
4. Write `commentary/<year>/<week>-back.py` or `-ahead.py`. A look-back is a newspaper front page: see “The look-back is a newspaper” below, and draw its photographs before step 5. A look-ahead is a fight promo: see “The look-ahead is a fight promo”.
5. Check it and save it:
   ```bash
   python3 tools/commentary.py write <year> <week> back
   ```
   It refuses anything that is untrue, untested or missing. Fix the sentence. Never loosen a test, and never edit the saved `.json`.
   For a look-ahead, write `commentary/<year>/<week>-chat.py` too, and save it with `python3 tools/commentary.py chat <year> <week>` (see “The WhatsApp message”).
   Then draw the picture that WhatsApp shows with the link, and look at it. The build fails without it:
   ```bash
   node tools/preview.js <year> <week> back
   ```
6. Build the site, take screenshots of the page at 1280 and 390 pixels wide, and look at them. Read it once as a member of the league would. Is it funny? Would they send it to somebody?
7. Run every check in `CLAUDE.md`. **Do not push yet.** Send the user the draft in the chat (for a look-back, the screenshots) and ask whether to publish it. Send the WhatsApp message with it (see “The WhatsApp message”), so that both are approved together.
8. When they say yes, make any changes they asked for (delete the unpublished `.json` and write it again), commit, `git pull --rebase`, push to `main`, and make sure the site has published and the new page opens. Then send the link to the new archive page, and the link that opens WhatsApp with the message written.

## What to write

- Every sentence is `say('text with {calculations}', 'test')`, exactly as on the Season summaries page. The helpers are in `tools/db/league.py`. If you need a new one, add it there.
- Link every game you mention, this week's and old ones, to its page in the data. Scores, margins and players' points do it by themselves. For the rest write `<<the words|season, week, "a manager">>`, as “Links to games” in `CLAUDE.md` explains. Headlines, decks and captions have no links to games.
- NFL players link to their pages by themselves, once each, at the first mention of the full name. If only the surname is used, write `<<Lamb|"CeeDee Lamb">>`. Writing the article lists any surname it could not place.
- Awards link to the Trophy hall by themselves, once each, at the first mention of the name. For other words write `<<seven playoff wins|"Most playoff wins">>`.
- **Test the claim itself.** Before you write that a game decided something, work out what would have happened if it had gone the other way, tie-breaks included.
- Plain, factual British English. Say what happened and let it be funny by itself. A look-back’s headlines are puns and wordplay. Everywhere else, no puns, slogans, hype, rhetorical questions or “not just X but Y”. No sentence that could be about any game.
- Where these rules say nothing, follow the *Associated Press Stylebook*, with British spelling.
- **Every figure has its unit, every time**: “scored 11.2 points”, “won by 34.56 points”, never “scored 11.2”. The same goes for yards, catches, dollars and the rest. Only a result (159.86–114.46) and a figure on its own, as in a table, go without. `say` refuses a score with no unit.
- First names only for managers. Tease people about their line-ups and nothing else.
- A stat correction or a late waiver after the article is saved does not need a rewrite, unless it makes something in it untrue.

### The look-ahead is a fight promo

“This week” sells the games. Its only purpose is to make people want to watch them. It is about rivalries, runs, revenge and what a win would mean.

**What to write about**

- **What a win does.** It levels the series, ends a run, puts somebody in his second final, knocks out the champion. Put this first.
- **The history between the two.** Who leads, who won the one that mattered, who has not beaten whom since when.
- **Runs and revenge.** What each has done since they last met, and who ended whose run.
- **The one player who is carrying a team**, named, with one figure at most, such as his average for each start since a turning point.
- **The biggest story of the moment**, at the top of the page. It changes with the time of year. In the first two months it is about this week: a rivalry, revenge, a good or bad start. From about four weeks before the playoffs it is who gets in and who misses out. In the playoffs it is the title, and what winning it would mean to whoever is left. Do not write about who might win the title before the playoffs are in sight.

**What never to write about**

- The scores of old games, or how many points a team scored or averages. “166.22 to 122.86” is dull. “Phil won” is enough.
- That goes for whole teams. A player may be the league’s top scorer, and a team may be carried by somebody, but “only Miguel has scored more than Aaron” is about points and stays out.
- More than one player’s figure in a game.
- One exception: in the last two weeks of the regular season, say how far apart two teams are on points if that decides who gets into the playoffs.
- Who was started, benched or left out, empty slots, what a better line-up would have scored, or what a keeper cost. That is for the look-back.
- A list of facts with no story in it.

| Dull | Good |
|---|---|
| He has won five of their nine. The last was in week 9, 166.22 to 122.86, and he did it with nobody in his defence slot. The Chiefs were on his bench with 22.5. | Phil leads the series 5–4. A win for Nelms levels it, and puts him in his second final. |
| Won six in a row, scoring more than 165 in five of them. Gibbs averages 27.2 a start. Keeping him cost a first-round pick. | Phil beat Nelms in week 9. Nelms has won all six games since, with star running back Jahmyr Gibbs averaging 32.4 points a start. |

If a figure goes with a stretch of games, work it out for those games (`per_start`), not for the season. Series are counted from 2017, as on the Rivals page (`series`). The program refuses scores, benches and line-ups, and anything over 55 words.

**The playoffs: “Tale of the tape”**

This is the standard design for every playoff week, the final included. The semi-finals are stacked one above the other, never behind buttons. The page draws the managers in boxing gloves and works out the tape by itself. Copy the shape of `commentary/2026/16-ahead.py`. You write:

- `TITLE`, and a `LEAD` of one short sentence.
- `STORY`: the biggest story, a title and two or three sentences.
- `GAMES`: every game of the week. A semi-final or final is `bout(name, rnd(figure, corner, title, text), …)` with three to five rounds. `corner` is the manager the round favours, and the higher seed goes first in the pair. A toilet bowl game is `bout(name, text)`, one to three sentences.
- `CIRCLE` and `CIRCLE_TEXT`, only when three of the teams left have each beaten the next one more often than not. The page calls it “Rock, paper, scissors”.
- `MORE`, if it is worth it: up to three short pieces of `(title, paragraphs)`.

**The regular season: “Fight night”**

Start from the briefing. It has the table, what each game is worth, how teams with the same record have done before, and everything that has happened between each pair:

```bash
python3 tools/fights.py <year> <week>
```

1. **Read all of it before you choose anything.** For each game, write down in one line why somebody who is not playing in it would care. If there is no answer, it is not a main event.
2. **Choose the main event, or two.** Take the game that could change the playoffs the most, or the one with the best history. Late in the season the briefing shows it: a game that moves nobody’s chances goes lower down, even if it is first against second. In the first two months every game is worth about the same, so choose by the story: a final being replayed, somebody who cannot beat somebody, a champion in trouble, two teams who have both lost everything. If two games are as good as each other, take the one with more between the two managers. When there is a good second story, give it the other main event.
3. **Find the headline, `STORY`.** It is the one thing at stake this week, in plain words, and the main events are why. Two or three sentences. It comes from the games: never pick a theme first and then look for games to fit it.
4. **Tell each game as a story with a question in it.** Who did what to whom, what has happened since, and what this game would settle. One turn in it is worth more than four facts. If two facts have nothing to do with each other, keep one.
5. **Every main event says what a win and a loss would do**, in `stake`. Tie it to the story, not only to the table: who gets revenge, whose run ends, who is as good as out. The page already shows everyone’s place now and the best and worst place for a win and a loss, so never list those in a sentence.
6. The other games get one to three sentences each and a different angle from each other.

Fifth to eighth go into the toilet bowl, and its winner has had the first pick of the next draft every year since 2021. Late in the season that is worth a mention for teams who cannot make the playoffs.

Copy the shape of `commentary/2026/15-ahead.py`.

Things worth looking for: a playoff game or a final between the two; who has won the last few; a run about to end or start; a champion or last year’s bottom team doing the opposite; a player facing the manager who had him last year; what has become of other teams with that record; a manager who has never won a title or not been in the playoffs for years.

Early in the season, be careful with small numbers. Three games are not form. Say what has happened and what it has led to before, not what it proves. Never say that somebody “needs” or “must” win unless the table says so.

Write only from what was known before the first game of the week.

```python
TITLE=say('…')                       # names the main event, for the archive
LEAD=[say('…')]                      # one short sentence above the headline. Use it for the best thing the headline leaves out
MAIN=[('A','B')]                     # one or two games
STORY=(say('…'),[[say('…','test'),say('…','test')]])   # the headline: 28 characters at most
GAMES={                               # the first name in a pair is in the red corner: give it to the one who is higher in the table
 ('A','B'):bout(say('A name for the fight'),say('…','test'),say('…','test'),stake=say('If A wins, … If B wins, …','test')),   # up to four sentences
 ('C','D'):bout(say('…'),say('…','test')),                                                                                     # up to three
}
MORE=[(say('…'),[[say('…','test')]])]  # optional
```

The other games appear in the order you write them, best first, and only main events have a `stake`. All the sentences of a game together may have 55 words, and a `stake` another 55, though half that is better. A number word in a name or a headline needs a test like any other. Type a figure as `{2018}` or `{'0–4'}`, with a test beside it that would fail if it were wrong. Claims that go back in time start at 2018, or 2017 for games between two managers. If the two main events are different stories, the headline is about the first.

`bout` names are two to five plain words, such as “The ghost of 2019”. Helpers: `series`, `h2h`, `meetings`, `run`, `losing_run`, `rank_after`, `record_after`, `titles`, `lost_finals`, `semi_winner`, `per_start` and the rest of `tools/db/league.py`.

Before you save it, read it as somebody in the league would, and rewrite any part that fails:

- Would you know, from the top of the page alone, which game to watch and why?
- Could any sentence be about another pair, or another week? Cut it.
- Does it say something the reader has forgotten, or did not know?

To try the writing on an old week, `python3 tools/fights.py <year> <week> --rewind <folder>` makes a copy of the database as it stood then. Put `LOEC_DATA=<folder>` in front of each command.

### Trophies in the news

These are stories, and the save is refused if a look-back leaves one out:

- **The belt**, only when it changes hands. Say who took it and from whom. When the holder keeps it, or does not play, leave it out.
- **The Rob Rampton Memorial Trophy**, for the highest-scoring regular season ever on total points, when somebody takes it. It can only change hands in the last week of the regular season. It is a highly exclusive honour (never “the most coveted”), so it is a big story. Use its full name.
- **Highest score (the trophy is called “Giving him the business”), longest win streak and most playoff wins**, only when somebody takes, matches or extends one.

- **The Calvin Johnson Award for Almost Winning**, a consolation prize for losing by a yard or less, whenever somebody gets one. Call it “the Calvin Johnson Award” at least once, and name the loser.

It can be a story of any size or a brief, whichever it deserves. It has to name the new holder and the belt or the record. Test it with `belt((y,w))`, `streak((y,w))`, `high_score((y,w))`, `high_season((y,w))`, or `most_playoff_wins((y,w))`: `belt((2026,15))[-1][0]=='Miguel'` and `belt((2026,15))[-1][3]=='Ben'`. A look-ahead can say that the belt is at stake.

### The draft, the deadline and the byes

Some weeks bring a story of their own. `python3 tools/occasions.py <year> <week>` says which, and gives the facts.

- **The draft**, in the first paper of the season (week 1). Report what came of it: a first pick who failed, a late one who won a game, a player gone before he had played, a keeper who was worth it or was not. One good story, not a list of picks. The save is refused if the draft is not in the paper.
- **The trade deadline**, in the paper for the week it falls (week 10, after the last game). Report the deals done at the last minute, or that nobody did one, and who needed one and sat still. The save is refused if the word “deadline” is not in the paper.
- **The byes**, from about week 5 to week 14, only when they caused somebody a real problem: he started a player who had no game, left a place empty, lost his best players all at once, or had to use somebody nobody has heard of. In week 10 of 2026 Rosen started three players on a bye and lost by 120.14 points. That is a story. Two teams being off is not. Test it with `bye(y,w,'Bo Nix')`, `idle`, `started` and `swap`.

### The season’s story in the playoffs

In every playoff week, the final included, the story of the season on the Season summaries page is brought up to date with the Gazette. The bracket, the prizes and the final table there change by themselves; the words do not. The save is refused until this is done.

1. Rewrite the entry for the season in `tools/summary.py` so that it reads as the story so far: what happened in the semi-finals or the final, and what it means. Do not only add a line at the end. Keep it as short as the other seasons, and cut what no longer matters.
2. Everybody who played in that week’s semi-finals or final has to be in it. The toilet bowl goes in if there is something to say. Name a winner only with a test that he won (`won(2026,16,'…')`).
3. After the final, give it a proper title in place of “So far”, like the other seasons, and an ending.
4. Set `TOLD` at the top of the file to the week.
5. Show it to the user with the draft of the paper, as a screenshot of that season on the page. Both are approved and published together. When they are live, send its link too: `seasons.html#y<year>`.

The rules on writing it are in `CLAUDE.md`, under “Writing on the Season summaries page”.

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
- To find it, look at each game’s benches and what a swap would have done, every signing, sacking and failed bid since the last issue with its day, players who faced a team that had dropped them, starters who did not play, and the NFL’s own figures for odd things. `swap`, `idle`, `losing_bids`, `failed`, `bye`, `held`, `dropped`, `got`, `on_day`, `weekday` and `stat` in `tools/db/league.py` are there for this.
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
- **Name players as the *Associated Press Stylebook* does**: “Browns running back Raheim Sanders”. See “Naming players” below.
- Keep a straight face. The joke is that it is reported seriously. A dry last line is welcome.
- Everything in it is true and tested, as everywhere else on the site. Never invent a quotation, a source, a motive or an event. Captions may joke about the drawing.
- Few numbers: one or two in a paragraph, and only where they are the point.

**Naming players**

Follow the sports section of the *Associated Press Stylebook*, with British spelling. The first time in a story, that means team and position in front of the full name, in lower case with no comma. After that, the surname alone.

| Not this | This |
|---|---|
| O’Keefe paid $20 on Friday for Raheim Sanders, a running back whom Phil had thrown out on Thursday. | O’Keefe paid $20 on Friday for Browns running back Raheim Sanders, whom Phil had thrown out on Thursday. |

Write `{intro("Raheim Sanders")}`, which takes his team and position from the database. It gives the team he plays for today, so if he has moved since the game, write the old one by hand. `write` refuses “Sanders, a running back”, and a position in capitals.

**The photographs**

They are drawn with the league’s cartoon cast and made to look as if a paparazzo took them: caught off guard, at night, through leaves or a window, with flash, grain, a date stamp, and a red ring or an arrow from the picture desk.

1. Write `commentary/<year>/<week>-photos.js`. `tools/photos.js` explains the kit: places, people, players from behind or under a coat, props, things in the way of the lens, and marks. Add to the kit when a story needs a new place or prop. Do not use the same place for the lead two weeks running.
2. `node tools/photos.js <year> <week>` writes them to `img/news/`. It needs Playwright and Pillow.
3. Look at every one. Faces must be clear of rings, tags, leaves and window bars, and the joke must be plain without the caption.
4. Managers are always the cartoons. NFL players are only seen from behind or covered up, never by their faces. No real photographs.
5. Every photograph needs an `alt`, which says what is in the picture, and a `caption`.

## The WhatsApp message

Every new page is shared in the league’s WhatsApp group. A person sends it. Never try to send it yourself.

```bash
python3 tools/whatsapp.py <year> <week> ahead                             # writes the look-ahead’s message and its link
python3 tools/whatsapp.py <year> <week> back                              # lists the stories
python3 tools/whatsapp.py <year> <week> back "<headline>" "<headline>"    # writes the message and its link
```

- It starts “Main headline: …”, and has two or three stories in all. A third goes in only if it is a great story, one that people who are not in it would open the page for.
- **A look-back** uses the headlines on the page and the lines under them. Never write new ones for the message.
- **A look-ahead** has its own, in `commentary/<year>/<week>-chat.py`: `CHAT=[(say(headline), say(text)), …]`, the main story first, with tests as usual. The titles on the page (“The race for three”, “Round four”) only make sense beside the pictures and the text. In the chat nobody has those.
  - The headline says who it is about and what is at stake, so that somebody who reads nothing else knows the story.
  - Under it goes one short sentence, 20 words at most, with just enough to explain the headline. Leave the rest for the page. Never describe the round or the format (“Two semi-finals, two places in the final”).
  - Test each one by covering the page: would a member of the league know why the game matters?

  | Says nothing | Tells the story |
  |---|---|
  | The race for three. Two semi-finals, two places in the final. | Miguel and Phil race to be the first to win three titles. Both are in the semi-finals, and they could meet in the final. |
  | Round four. Miguel v Ben | Ben gets another go at Miguel, who ended his winning run. Miguel stopped him at six in a row last week, and this time the loser is out. |
- No emoji. WhatsApp’s link turns them into a black diamond.
- Build the site and draw the preview before you write the message. The `?v=` on the end of the address comes from them. It makes WhatsApp fetch the preview again if it has changed, because it keeps an old one.
- Give the message in the chat as it will look, and its link as one the user can tap. Offer it only once the page is live, or WhatsApp keeps an empty preview.

The preview under the link says “Week 15 look-back, 2026 | League of Extraordinary Cunts”, then the main headline, with the picture from `tools/preview.js`: the splash photograph, or the main events in their gloves.

## The archive

- A published photograph in `img/news/` is never deleted.
- The `.json` file is the published article, and pages are built from it alone. An old article keeps saying what it said that week.
- A saved article is never deleted, moved or quietly rewritten. To correct a mistake, change the `.py` and run `write` with `--correct "why"`. The page keeps its address and its date, and shows a note.
- The rules on addresses are in `CLAUDE.md`, under “Addresses never break”. `tools/commentary.py check` enforces them, `tools/test_commentary.py` tests that it does, and GitHub publishes nothing if either fails.
