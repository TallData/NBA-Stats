"""Package one coherent nightly snapshot for article readers."""
import csv
import json
import sys
from pathlib import Path


def build(state, current):
    games = sorted(state["games"].values(), key=lambda game: game["date"])
    if len(games) != current["games"] or (games and games[-1]["date"] != current["through"]):
        raise ValueError("Card cutoff differs from Classic")
    players = {}
    for game in games:
        seen = set()
        for team, rows in game["teams"].items():
            opponent = next((t for t in game["teams"] if t != team), "—")
            for pid, name, minutes, pts, reb, ast, *_ in rows:
                if pid in seen:
                    raise ValueError("Duplicate appearance")
                seen.add(pid)
                player = players.setdefault(pid, dict(log=[]))
                player.update(name=name, team=team)
                player["log"].append([game["date"], pts, reb, ast, opponent, minutes])
    for player in players.values():
        log = player["log"]
        for key, sample in [("season", log), ("recent", log[-5:])]:
            player[key] = [round(sum(g[i] for g in sample)/len(sample), 1) for i in (1, 2, 3)]
    for row in current["rows"]:
        player = players[row["id"]]
        if len(player["log"]) != row["gp"] or player["season"] != row["line"]:
            raise ValueError("Season averages differ from Classic")
        player.update(rank=row["rank"], score=row["score"])
    return dict(season=current["season"], through=current["through"], players=players)


def peaks():
    best = {}
    with open("outputs/tpvi2/all_seasons.csv") as src:
        for row in csv.DictReader(src):
            pid = row["playerID"]
            if pid not in best or float(row["hybrid"]) > best[pid]["score"]:
                best[pid] = dict(name="Magic Johnson" if pid == "johnsma02" else row["player_name"], year=int(row["year"]), score=float(row["hybrid"]))
    with open("outputs/season_lines.csv") as src:
        for row in csv.DictReader(src):
            p = best[row["playerID"]]
            if p["year"] == int(row["year"]):
                p.update(gp=int(row["GP"]), team=row["tmID"])
                p["season"] = [round(int(row[k])/p["gp"], 1) for k in ("points","rebounds","assists")]
    return list(best.values())


if __name__ == "__main__":
    root = Path(sys.argv[1])
    data = build(*(json.loads((root / f).read_text()) for f in ("slates.json", "current.json")))
    data["history"] = peaks()
    (root / "players.json").write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False))
