# Working on this site

The `.html` files are generated. Edit `tools/p_*.py` and run `python3 tools/build.py`. See `README.md` for what each file does.

## Changing the Cuntstitution (`tools/p_rules.py`)

Whenever a rule is rephrased, replaced, corrected or removed, however small the change:

1. Add an entry to `LOG` under the current year, saying what changed and why.
2. **Quote the old wording in full** with `was('…')`, copied word for word from the rule as it stood, with its clause number. A reader must be able to tell exactly what was removed or changed without looking anywhere else. A summary such as "the review period is removed" is not enough.
3. For a rephrased rule, make sure the new wording is in the rule itself and link to it with `ref()`.
4. If later clauses move up or down a letter, say so, and fix every `ref()` that points to them.

Never delete or rewrite older `LOG` entries. Never change a rule unless the user asks: if it disagrees with Sleeper, tell them.

The only text to leave out of a quote is private detail (surnames, Sleeper links or IDs). Put a description in square brackets in its place.

## Explanations go in tooltips

Never put a paragraph on a page to explain how something is counted, what a column means, where data comes from or what is missing. Put it in a tooltip next to the thing it explains, with `tip('…')` from `tools/base.py`. The visible page is for results and stories. A colour key or a label of a few words is fine.

## Pages

The main pages are Home, This week, Historical record and Rules. Everything else goes under League lore. The two lists are `MAIN` and `LORE` in `tools/base.py`. The home page only links to pages and has no content of its own.

## Figures

- Check every number against `tools/data.json` before publishing it.
- Use totals for things that are won: titles, finals, playoff wins, playoffs reached, toilet bowls. Use rates for everything week to week (win %, points per game, best and worst weeks), because managers joined in different years.
- Write “points per game”, not “points a game”.
- In a comparison table, highlight both the highest and the lowest figure in each column. Past league members are hidden, and left out of the highest and lowest, unless the reader turns on “Show past league members”.
- The playoffs have been the top four of the table every year since 2015, including the six-team season.
- The champions of 2015, 2016 and 2017 count as having made the playoffs, reached the final and won two playoff games that year. Other playoff results from those years are unknown.
- Toilet bowl: until 2020 the losers went through on Sleeper, and since 2021 the winners have. Whoever comes out of it gets the first pick of the next draft. There is no known toilet bowl before 2018.
