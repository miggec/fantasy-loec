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

## Figures

- Check every number against `tools/data.json` before publishing it.
- When comparing managers, prefer rates (per season, per game, percentages) to totals, because they joined in different years.
