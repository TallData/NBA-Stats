import datetime as dt
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from freshness import validate, EAST

now = dt.datetime(2026, 12, 25, 20, tzinfo=EAST)
snapshot = dict(games=1, through="2026-12-23", rows=[{}])
ledger = dict(checked="2026-12-24", games={"1": dict(date="2026-12-23")})
validate(snapshot, ledger, now)  # Off day, UTC already Dec 26
for change in [dict(checked="2026-12-23"), dict(games={})]:
    try:
        validate(snapshot, {**ledger, **change}, now)
    except ValueError:
        continue
    raise AssertionError(change)
