"""Build a season seed from opening day through a closed Eastern date."""
import json
import sys
from pathlib import Path
import current as c


def backfill(root,through,get=c.feed.request):
    games={}
    day=c.START
    while day<=through:
        events=c.slate(get(c.feed.API+"scoreboard?dates="+day.strftime("%Y%m%d"))["events"])
        c.require(events is not None, f"open games on {day}")
        for e in events:
            if c.regular(e):
                gid=e["id"]
                c.require(gid.isdigit() and gid not in games,"duplicate game")
                games[gid]=c.extract(get(c.feed.API+"summary?event="+gid),e,day)
        day+=c.DAY
    c.check_standings(games,get)
    items=json.loads((root/"games.json").read_text())
    for date in sorted({g["date"] for g in items}):
        subset={k:v for k,v in games.items() if v["date"]<=date}
        c.annotate(items,subset,c.snapshot(subset,date))
    snap=c.snapshot(games,max(g["date"] for g in games.values()))
    state=dict(year=c.YEAR,checked=str(through),games=games)
    (root/"slates.json").write_text(json.dumps(state,ensure_ascii=False)+"\n")
    for name,obj in [("games",items),("current",snap)]:
        (root/(name+".json")).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n")


if __name__=="__main__":
    backfill(Path(sys.argv[1]),c.dt.date.fromisoformat(sys.argv[2]))
