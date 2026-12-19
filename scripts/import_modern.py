"""Normalize Sumitro Datta's NBA archive to season-start years. Run from repo root."""
import csv
import io
import sys
import zipfile
from pathlib import Path
from collections import Counter

out = Path("data/modern")
out.mkdir(exist_ok=True)
archive = zipfile.ZipFile(sys.argv[1])
years = range(2012, 2026)
east = set("ATL BOS BRK CHA CHO CHI CLE DET IND MIA MIL NYK ORL PHI TOR WAS".split())
west = set("DAL DEN GSW HOU LAC LAL MEM MIN NOH NOP OKC PHO POR SAC SAS UTA".split())
# Source ID -> legacy ID for players spanning the boundary.
aliases = dict(davised01="davised02", mooreet01="mooree_01", mbahalu01="mbahlu01",
               ginobma01="ginobem01", ndiayha01="n_diaha01", thomptr01="thomptr02",
               morrima02="morrima03", morrima03="morrima02")


def read(name):
    with archive.open(name + ".csv") as file:
        return list(csv.DictReader(io.TextIOWrapper(file, encoding="utf-8-sig")))


def write(name, header, rows):
    with (out / name).open("w", encoding="utf8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(sorted(rows))


players = read("Player Totals")
prior = {r["player_id"] for r in players if int(r["season"]) <= 2012 and r["lg"] == "NBA"}
with open("data/Stats_Extended_Before_2013/basketball_players.csv", encoding="latin1") as f:
    legacy = {r["playerID"] for r in csv.DictReader(f) if r["lgID"] == "NBA"}

teams = {}
for r in read("Team Totals"):
    y, team = int(r["season"]) - 1, r["abbreviation"]
    if y not in years or r["lg"] != "NBA" or team not in east | west:
        continue
    assert (y, team) not in teams
    teams[y, team] = ["EC" if team in east else "WC", int(r["pts"]), r["fga"], r["ast"], int(r["g"])]
for y in years:
    games = [v[-1] for (year, _), v in teams.items() if year == y]
    assert len(games) == 30 and sum(games) == {2012:2458, 2019:2118, 2020:2160}.get(y, 2460), (y, sum(games))

rows, keys, points = [], {}, Counter()
fields = "g mp pts trb ast stl blk tov pf fga fg fta ft".split()
for r in players:
    y, team, pid = int(r["season"]) - 1, r["team"], r["player_id"]
    if y not in years or r["lg"] != "NBA" or team.endswith("TM"):
        continue
    assert (y, team) in teams
    key = aliases.get(pid, pid) if pid in prior else "modern_" + pid
    assert pid not in prior or key in legacy, (pid, key)
    keys[key] = (pid, r["player"], r["pos"])
    stats = [int(r[f]) for f in fields]
    points[y, team] += stats[2]
    rows.append([y, team, key, *stats])
assert len(keys) == len({v[0] for v in keys.values()})
for k, v in teams.items():
    assert points[k] == v[1], (k, points[k], v[1])
write("players.csv", "year tmID playerID GP minutes points rebounds assists steals blocks turnovers PF fgAttempted fgMade ftAttempted ftMade", rows)
write("teams.csv", "year tmID confID o_pts o_fga o_asts games", [[*k,*v] for k,v in teams.items()])
write("key.csv", "bioID sourceID useFirst pos", [[k,*v] for k,v in keys.items()])
