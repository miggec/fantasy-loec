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
4. Write `commentary/<year>/<week>-back.py` or `-ahead.py`. Both have a `TITLE`, a `LEAD`, and if it is worth it `MORE`, a list of `(title, paragraphs)`. A look-back has `STORIES`: copy the shape of `commentary/2026/15-back.py`. A look-ahead has `GAMES`, a dictionary of `(manager, manager): (title, paragraphs)` with every game of the week in it.
5. Check it and save it:
   ```bash
   python3 tools/commentary.py write <year> <week> back
   ```
   It refuses anything that is untrue, untested or missing. Fix the sentence. Never loosen a test, and never edit the saved `.json`.
6. Read the finished page once as a member of the league would.
7. Run every check in `CLAUDE.md`. **Do not push yet.** Send the user the full text of the draft in the chat and ask whether to publish it.
8. When they say yes, make any changes they asked for (delete the unpublished `.json` and write it again), commit, `git pull --rebase`, push to `main`, and make sure the site has published and the new page opens. Then send the links to the new archive pages.

## What to write

- Every sentence is `say('text with {calculations}', 'test')`, exactly as on the Summaries page. The helpers are in `tools/db/league.py`. If you need a new one, add it there.
- **Test the claim itself.** Before you write that a game decided something, work out what would have happened if it had gone the other way, tie-breaks included.
- **Look-ahead:** what each side needs, their last few results, their record against each other, who is in form, injuries only if the data shows them. Do not predict a winner as if it were a fact.
- Two to four sentences a paragraph, one to three paragraphs a game or story. In the playoffs, cover the toilet bowl too, briefly.
- Plain, factual British English. Say what happened and let it be funny by itself. No puns, slogans, hype, rhetorical questions or “not just X but Y”. No sentence that could be about any game.
- First names only. Tease people about their line-ups and nothing else.
- A stat correction or a late waiver after the article is saved does not need a rewrite, unless it makes something in it untrue.

### The look-back tells stories

The look-back is not a match report. The scores are listed at the bottom of the page by themselves, and every line-up is one click away. The article is about what the week meant.

Write `STORIES`, three to five of them, most interesting first: `(title, [(manager, 'win' or 'sad' or '')], (manager, manager) or None, paragraphs)`. The pair is the game the story belongs to. A game with no story still gets its score and its link.

**Before writing, go looking.** Spend most of the time here. Compare the week with the whole season and with every season before it:

- **Season-long threads that moved or ended:** a run of wins, a collapse, two managers changing places over a month, someone who has been unlucky or lucky all year, a team nobody has touched since the draft.
- **Match-ups that mattered:** old scores between the two, a rematch to come, a result that changed who plays whom. Say what would have happened otherwise.
- **People and players:** the player somebody dropped who beats him, the expensive bid that paid off or did not, the keeper who failed, the same mistake three weeks running.
- **Oddities:** a first, a worst ever, a statistic nobody has noticed. Check it against every season with line-ups before saying “ever”.
- **Threads from earlier articles.** Read the last few in the archive. Pick up what they left open, and do not tell the same story twice unless it has moved on.

Rules for it:

- If a paragraph could be written from the score sheet alone, cut it. At most two scores in a story, and only where the number is the point. No lists of who scored what.
- Titles are claims too. A test has to prove the whole of the title, not just part of it.
- Each story needs a point you can say in one sentence. If you cannot, leave it out. Three good ones beat five.
- Do not go round the games in order, and do not feel you must mention everyone.

## The archive

- The `.json` file is the published article, and pages are built from it alone. An old article keeps saying what it said that week.
- A saved article is never deleted, moved or quietly rewritten. To correct a mistake, change the `.py` and run `write` with `--correct "why"`. The page keeps its address and its date, and shows a note.
- The rules on addresses are in `CLAUDE.md`, under “Addresses never break”. `tools/commentary.py check` enforces them, `tools/test_commentary.py` tests that it does, and GitHub publishes nothing if either fails.
