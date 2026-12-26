"""Nightly Classic snapshots from completed Eastern-date NBA slates."""
import datetime as dt
import json
import statistics as st
import sys
from collections import Counter, defaultdict
from pathlib import Path
import game_feed as feed
import reconcile

DAY = dt.timedelta(days=1)
START = dt.date(2026,10,1)
YEAR = 2027
LABEL = "2026–27"
FIELDS = "gp min pts reb ast tov fga fta".split()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def percentiles(values):
    counts = Counter(values)
    result = {}
    seen = 0
    for v,n in sorted(counts.items()):
        result[v] = 100*(seen+(n-1)/2)/(len(values)-1) if len(values)>1 else 50
        seen += n
    return [result[v] for v in values]


def rate(stints):
    """Each stint is a team, player ID, display name and positive-GP totals."""
    teams, players = defaultdict(Counter), defaultdict(Counter)
    minutes = defaultdict(Counter)
    names = {}
    for team,pid,name,stats in stints:
        teams[team].update(stats)
        players[pid].update(stats)
        minutes[pid][team] += stats["min"]
        names[pid] = name
    tempo = {k:(s["fga"]+.44*s["fta"])/s["min"] for k,s in teams.items()}
    pool, signals = [], []
    for pid,p in players.items():
        g,m = p["gp"],p["min"]
        shots=p["fga"]+.44*p["fta"]
        if g<20 or m<10*g or not shots:
            continue
        exposure=sum(n*tempo[k] for k,n in minutes[pid].items())
        require(exposure>0,"bad exposure")
        signals.append([p["pts"]/exposure,p["pts"]/(2*shots),p["ast"]/exposure,
                        p["reb"]/exposure,-p["tov"]/(shots+p["ast"]+p["tov"]),m/g,g])
        pool.append(dict(id=pid,name=names[pid],team="/".join(minutes[pid]),gp=g,
                         line=[round(p[k]/g,1) for k in ("pts","reb","ast")]))
    if not signals:
        return []
    rates = [s[0] for s in signals]
    mean,sd = st.mean(rates),st.stdev(rates) if len(pool)>1 else 0
    for r,raw,percent in zip(pool,rates,zip(*(percentiles(c) for c in zip(*signals)))):
        score,eff,play,boards,safe,load,games = percent
        score = (score+50+20*((raw-mean)/sd if sd else 0))/2
        r["score"] = .15*score+.85/.75*(.20*eff+.15*play+.15*(.75*boards+.25*safe)+.15*load+.10*games)
    pool.sort(key=lambda r:(-r["score"],r["id"]))
    last=None
    for i,r in enumerate(pool,1):
        if r["score"]!=last:
            rank=i
        last=r["score"]
        r["rank"]=rank
    return pool


def slate(events):
    finals=[]
    for e in events:
        if e["season"]["type"] not in (2,3) or e["season"]["year"]!=YEAR:
            continue
        state=e["status"]["type"]["name"]
        if state in ("STATUS_POSTPONED","STATUS_CANCELED","STATUS_CANCELLED"):
            continue
        if state!="STATUS_FINAL":
            return None
        finals.append(e)
    return finals


def regular(e):
    notes=" ".join(i.get("headline","") for i in e["competitions"][0].get("notes",[])).lower()
    return e["season"]["type"]==2 and not ("cup" in notes and ("championship" in notes or "cup final" in notes))


def extract(game,event,date):
    h=game["header"]
    comp=h["competitions"][0]
    require(str(h["id"])==event["id"] and comp["status"]["type"]["name"]=="STATUS_FINAL","wrong final")
    require(dt.datetime.fromisoformat(comp["date"].replace("Z","+00:00")).astimezone(feed.EAST).date()==date,"incorrect game day")
    scores={t["team"]["id"]:int(t["score"]) for t in event["competitions"][0]["competitors"]}
    teams={}
    seen=set()
    for side in game["boxscore"]["players"]:
        block=side["statistics"][0]
        players=[]
        for row in block["athletes"]:
            if row.get("didNotPlay"):
                continue
            a=row["athlete"]
            pid=str(a["id"])
            require(pid not in seen,"duplicate player")
            seen.add(pid)
            s=dict(zip(block["labels"],row["stats"]))
            # ESPN rounds minutes and sometimes prints -- for a sub-minute appearance.
            minutes=int(s["MIN"]) if s["MIN"]!="--" else 0
            fg,fga=map(int,s["FG"].split("-"))
            ft,fta=map(int,s["FT"].split("-"))
            three=int(s["3PT"].split("-")[0])
            require(int(s["PTS"])==2*fg+three+ft and three<=fg<=fga and ft<=fta,"invalid shooting line")
            players.append([pid,a["displayName"],minutes,int(s["PTS"]),int(s["REB"]),int(s["AST"]),int(s["TO"]),fga,fta])
        require(sum(p[3] for p in players)==scores[side["team"]["id"]],"team score mismatch")
        require(sum(p[2] for p in players)>=230,"missing minutes")
        teams[side["team"]["abbreviation"]]=players
    require(len(teams)==2,"expected both teams")
    return dict(date=str(date),teams=teams)


def totals(games):
    for game in games.values():
        for team,rows in game["teams"].items():
            for pid,name,*stats in rows:
                yield team,pid,name,dict(zip(FIELDS,[1]+stats))


def snapshot(games,day):
    prev={r["id"]:r for r in rate(totals({k:g for k,g in games.items() if g["date"]<day}))}
    rows=rate(totals(games))
    for r in rows:
        before=prev.get(r["id"])
        r["move"]=before["rank"]-r["rank"] if before else None
        r["score"]=round(r["score"],2)
    return dict(season=LABEL,through=day,games=len(games),rows=rows)


def annotate(items,games,snap):
    by_id={p["id"]:p for p in snap["rows"]}
    for item in items:
        g=games.get(item["id"])
        if not g or g["date"]!=snap["through"]:
            continue
        winner=item["teams"][0][0]
        rows=g["teams"][winner]
        leader=max(rows,key=lambda p:(p[3],p[1]))
        p=by_id.get(leader[0])
        if not p:
            eligible=[by_id[r[0]] for r in rows if r[0] in by_id]
            if not eligible:
                item["current"]="No winning player in this game has qualified for Classic yet."
                continue
            p=min(eligible,key=lambda p:p["rank"])
        move=p["move"]
        change=("newly qualified" if move is None else "unchanged" if not move else
                ("up " if move>0 else "down ")+str(abs(move)))
        item["current"]=(f"After the {snap['through']} slate, {p['name']} ranked #{p['rank']} of {len(by_id)} "
                         f"in {LABEL} TPVI Classic at {p['score']:.2f} ({change} since the previous slate).")


def replay(games, items, day, get, history):
    """Re-read every recorded regular-season final in the trailing seven Eastern dates."""
    notes = {item["id"]: item for item in items}
    since = str(day - 6*DAY)
    for gid, old in games.items():
        if not since <= old["date"] <= str(day):
            continue
        summary = get(feed.API+"summary?event="+gid)
        event = summary["header"]
        require(str(event["id"]) == gid, "unexpected replay game")
        fresh = extract(summary, event, dt.date.fromisoformat(old["date"]))
        require(set(old["teams"]) == set(fresh["teams"]), "replay teams changed")
        reconcile.validate(gid, fresh, summary)
        if fresh != old:
            print("Updated player totals", gid, old["date"])
            games[gid] = fresh
        if gid in notes:
            reconcile.refresh_item(notes[gid], feed.report(summary, history)[0])


def rebuild(games, items, since):
    """Recompute both sides of every affected rank change and each retained dated note."""
    through = max(game["date"] for game in games.values())
    dates = {games[i["id"]]["date"] for i in items if i["id"] in games}
    for date in sorted({d for d in dates if d >= since} | {through}):
        subset = {k:g for k,g in games.items() if g["date"] <= date}
        snap = snapshot(subset, date)
        annotate(items, subset, snap)
    return snap


def daily(root,day,get=feed.request,*,correct_only=False):
    state_path=root/"slates.json"
    state=json.loads(state_path.read_text())
    require(state["year"]==YEAR,"wrong season")
    games=state["games"]
    first=dt.date.fromisoformat(state["checked"])+DAY
    if correct_only:
        day = first - DAY
    if first>day+DAY or (first>day and not games):
        print("Already processed",day)
        return
    advancing = first <= day
    history=feed.archive() if not correct_only else {}
    items=json.loads((root/"games.json").read_text())
    snap=json.loads((root/"current.json").read_text())
    since = str(day - 6*DAY)
    if correct_only:
        since = "2026-12-23"
        for gid, game in games.items():
            reconcile.correct(gid, game)
        for item in items:
            reconcile.offline_note(item)
    else:
        replay(games, items, day, get, history)
    while first<=day:
        events=slate(get(feed.API+"scoreboard?dates="+first.strftime("%Y%m%d"))["events"])
        if events is None:
            print("Waiting for unfinished slate",first)
            return
        new={}
        added=False
        for e in events:
            gid=e["id"]
            require(gid.isdigit() and gid not in new and gid not in games,"duplicate game")
            summary=get(feed.API+"summary?event="+gid)
            if regular(e):
                games[gid]=extract(summary,e,first)
                reconcile.validate(gid, games[gid], summary)
                added=True
            new[gid]=summary
        if added:
            snap=snapshot(games,str(first))
        if events:
            items=feed.batch(items,first,events,new,history)
            annotate(items,games,snap)
        first+=DAY
    if games:
        snap = rebuild(games, items, since)
    if advancing:
        check_standings(games,get)
    state["checked"]=str(day)
    for filename,value in [("slates.json",state),("games.json",items),("current.json",snap)]:
        (root/filename).write_text(json.dumps(value,ensure_ascii=False,indent=None if filename=="slates.json" else 2)+"\n")
    print(day,len(games),"regular season games",len(snap["rows"]),"ranked")


def check_standings(games,get):
    data=get(f"https://site.api.espn.com/apis/v2/sports/basketball/nba/standings?season={YEAR}")
    counts=Counter(t for g in games.values() for t in g["teams"])
    expected={}
    for group in data["children"]:
        for entry in group["standings"]["entries"]:
            stats={i["name"]:i.get("value") for i in entry["stats"]}
            expected[entry["team"]["abbreviation"]]=int(stats["wins"]+stats["losses"])
    require(len(expected)==30 and counts==Counter(expected),"standings out of sync, retry later")


if __name__=="__main__":
    daily(Path(sys.argv[1]),dt.datetime.now(feed.EAST).date()-DAY, correct_only="--correct-only" in sys.argv[2:])
