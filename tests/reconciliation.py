"""Offline correction, shooting-integrity, rolling date and snapshot regression tests."""
import datetime as dt
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import current as c
import reconcile as r

day = dt.date(2026, 12, 25)


def row(pid, fga, pts=10):
    return [pid, pid, 30, pts, 7, 1, 1, fga, 2]


spurs = dict(date="2026-12-23", teams={"SA":[row("5037871",14), row("4592479",7), row("rest",52)]})
for _ in range(2):
    r.correct(r.SPURS, spurs)
    assert spurs["teams"]["SA"][0][7] == 13
    assert spurs["teams"]["SA"][1][4] == 6

utah = dict(date="2026-12-23", teams={"UTAH":[row("u",80)],"NY":[row("n",83)]})
note = dict(id=r.UTAH, date=utah["date"], headline="headline", analysis="editorial note",
            teams=[["UTAH",127,48,51,28,61.1],["NY",114,54,42,18,57.8]],
            body=["", "UTAH shot 61.1%"], recap="AP", related="link")
r.offline_note(note)
assert note["teams"][0][-1] == 61.9 and note["body"][1] == "UTAH shot 61.9%"
assert note["recap"] == "AP" and note["analysis"] == "editorial note" and note["related"] == "link"


def sample():
    box = dict(teams=[],players=[])
    for team, fg, threes in [("UTAH", "41-80", "17-35"), ("NY", "41-83", "14-42")]:
        stats = [fg, threes, "2-2"]
        fields = ("fieldGoalsMade-fieldGoalsAttempted", "threePointFieldGoalsMade-threePointFieldGoalsAttempted",
                  "freeThrowsMade-freeThrowsAttempted")
        box["teams"].append(dict(team={"abbreviation":team},
                                statistics=[dict(name=f,displayValue=s) for f,s in zip(fields,stats)]))
        block = dict(labels=["FG","3PT","FT"], athletes=[dict(stats=stats),dict(didNotPlay=True)])
        box["players"].append(dict(team={"abbreviation":team},statistics=[block]))
    return dict(boxscore=box)


summary = sample()
summary["boxscore"]["teams"][0]["statistics"][0]["displayValue"] = "41-81"
r.validate(r.UTAH, utah, summary)
assert summary["boxscore"]["teams"][0]["statistics"][0]["displayValue"] == "41-80"
for i, mismatch in [(0,"40-80"),(0,"41-81"),(1,"16-35"),(1,"17-36"),(2,"1-2"),(2,"2-3")]:
    bad = sample()
    bad["boxscore"]["teams"][0]["statistics"][i]["displayValue"] = mismatch
    try:
        r.validate("1", utah, bad)
    except ValueError:
        pass
    else:
        raise AssertionError(mismatch)

# A correction on day -6 must affect the prior-day ranks used for movement.
games = {str(i): dict(date=str(day-(20-i)*c.DAY),
                      teams={"A":[row("a", 10)],"B":[row("b", 10)]}) for i in range(21)}
games["20"]["teams"]["B"][0][3] = 11
items = [dict(id="20", teams=[["B"],["A"]], analysis="preserve")]
before = c.snapshot(games, str(day))
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    for file, obj in [("current",before),("games",items),
                      ("slates",dict(checked=str(day), year=c.YEAR, games=games))]:
        (root/(file+".json")).write_text(json.dumps(obj))

    calls = []
    def get(url):
        gid = url.split("=")[-1]
        calls.append(gid)
        return dict(header=dict(id=gid))

    def extract(_, event, date):
        gid = event["id"]
        assert str(date) == games[gid]["date"]
        if gid == "14":
            games[gid]["teams"]["A"][0][3] = 15
        return games[gid]

    with patch.object(c,"extract",extract),patch.object(r,"validate"),patch.object(c.feed,"archive",return_value={}), \
            patch.object(c.feed,"report",return_value=(None,None)),patch.object(r,"refresh_item"):
        c.daily(root,day,get)
        assert calls == list(map(str,range(14,21)))
        after = json.loads((root/"current.json").read_text())
        assert after == c.snapshot(games,str(day)) and after != before
        assert after["rows"][1]["move"] != before["rows"][1]["move"]
        saved = {p:p.read_bytes() for p in root.iterdir()}
        c.daily(root,day,get)
        assert all(p.read_bytes() == content for p,content in saved.items())
        assert json.loads((root/"games.json").read_text())[0]["analysis"] == "preserve"
print("Reconciliation checks passed")
