"""Classic parity, completeness, slate and retry checks. No network."""
import sys
import tempfile
import csv
import json
import datetime as dt
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import current as c

with open("data/modern/players.csv") as f:
    all_rows=list(csv.DictReader(f))
with open("outputs/tpvi2/all_seasons.csv") as f:
    ref={(r["year"],r["playerID"]):float(r["hybrid"]) for r in csv.DictReader(f)}
cols="GP minutes points rebounds assists turnovers fgAttempted ftAttempted".split()
n=0
for year in sorted({r["year"] for r in all_rows}):
    stats=[(r["tmID"],r["playerID"],"",dict(zip(c.FIELDS,[int(r[k]) for k in cols])))
           for r in all_rows if r["year"]==year and int(r["GP"])>0]
    calculated=c.rate(stats)
    expected={pid:v for (y,pid),v in ref.items() if y==year}
    assert {p["id"] for p in calculated}==set(expected),year
    for r in calculated:
        assert abs(r["score"]-expected[r["id"]])<1e-8,(year,r,expected[r["id"]])
    n+=len(calculated)
print("Classic scores reproduced:",n)
def event(state,note=""):
    return dict(season=dict(year=c.YEAR,type=2),status=dict(type=dict(name=state)),
                competitions=[dict(notes=[dict(headline=note)])])
done=event("STATUS_FINAL")
assert not c.regular(event("STATUS_FINAL","NBA Cup Championship"))
assert c.slate([done,event("STATUS_IN_PROGRESS")]) is None
assert c.slate([done,event("STATUS_POSTPONED")])==[done]
with tempfile.TemporaryDirectory() as folder:
    root=Path(folder)
    (root/"slates.json").write_text(json.dumps(dict(checked="2026-12-17",year=c.YEAR,games={})))
    (root/"games.json").write_text("[]")
    (root/"current.json").write_text("{}")
    day=dt.date(2026,12,18)
    before={p:p.read_bytes() for p in root.iterdir()}
    c.daily(root,day,lambda url:dict(events=[done,event("STATUS_IN_PROGRESS")]))
    assert all(p.read_bytes()==v for p,v in before.items())
    c.daily(root,day-c.DAY,lambda url:1/0)
    assert all(p.read_bytes()==v for p,v in before.items())
