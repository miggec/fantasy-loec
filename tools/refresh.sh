#!/bin/sh
# The daily job, for GitHub or for any computer with Python 3.12 or newer. It changes files and does not commit them.
# If a step fails it stops, and nothing should be committed or published.
set -e
cd "$(dirname "$0")/.."
python3 tools/db/scrape.py
python3 tools/db/lock.py
python3 tools/db/check.py
python3 tools/build.py >/dev/null
