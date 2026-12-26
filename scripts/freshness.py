"""Stamp only a complete local batch, or audit the published snapshot."""
import datetime as dt
import json
from pathlib import Path
import sys
from urllib.request import urlopen
from zoneinfo import ZoneInfo

EAST = ZoneInfo("America/New_York")


def validate(snapshot, ledger, now):
    yesterday = (now.astimezone(EAST).date() - dt.timedelta(days=1)).isoformat()
    if ledger["checked"] < yesterday:
        raise ValueError(f'Overnight refresh delayed: checked {ledger["checked"]}, expected {yesterday}')
    games = ledger["games"]
    if (len(games) != snapshot["games"] or not snapshot["rows"]
            or max(g["date"] for g in games.values()) != snapshot["through"]
            or snapshot["through"] > ledger["checked"]):
        raise ValueError("Published rankings disagree with game ledger")


def main(source):
    now = dt.datetime.now(dt.timezone.utc)
    remote = source.startswith("https://")

    def read(name):
        if remote:
            with urlopen(f"{source}/{name}.json?v={int(now.timestamp())}", timeout=30) as response:
                return json.load(response)
        return json.loads((Path(source) / f"{name}.json").read_text())

    snapshot, ledger = read("current"), read("slates")
    validate(snapshot, ledger, now)
    if remote:
        if snapshot.get("checked") != ledger["checked"] or not snapshot.get("refreshedAt"):
            raise ValueError("Missing or outdated dashboard refresh metadata")
    else:
        snapshot.update(checked=ledger["checked"], refreshedAt=now.isoformat(timespec="seconds"))
        (Path(source) / "current.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2)+"\n")
    print("Last verified", snapshot["refreshedAt"], "checked through", ledger["checked"])


if __name__ == "__main__":
    main(sys.argv[1])
