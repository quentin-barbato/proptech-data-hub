# ADR 003 — Version the small source datasets

The demo needs examples that reviewers can inspect without running Python.
Keeping every row in the generator made business examples harder to review.
Checking in all 10,000 rows would make changes to the demo harder to spot.

Store the 25 rows per application in `data/synthetic/` and generate the
additional 4,975 rows per source only for batch tests. Keep expected matches
in `tests/fixtures/` so they never enter a source table.

The `seed` command delegates table creation and inserts to one loader.
The loader reads SQL and CSV files from the repository checkout. Run it
with uv's default editable installation. A standalone wheel does not
include these files.
