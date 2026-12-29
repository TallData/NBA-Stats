import sys
sys.path.insert(0, "scripts")
from player_cards import build, peaks

games = {i: dict(date=f"2026-12-0{i}", teams={"A" if i<5 else "B":
         [["1","Example Player",30,i,2*i,3*i,0,0,0]]}) for i in range(6,0,-1)}
games[2]["teams"]["A"].append(["2","Short Sample",0,0,0,0,0,0,0])
current = dict(through="2026-12-06", season="2026–27", games=6, rows=[])
players = build(dict(games=games),current)["players"]
assert players["1"]["season"] == [3.5,7,10.5]
assert players["1"]["recent"] == [4,8,12]
assert players["1"]["team"] == "B"
assert players["2"]["recent"] == [0,0,0] and "rank" not in players["2"]
assert any(p["name"] == "Magic Johnson" for p in peaks())
for bad in [dict(current,games=7), dict(current,rows=[dict(id="1",gp=6,line=[0,0,0])])]:
    try:
        build(dict(games=games),bad)
    except ValueError:
        continue
    raise AssertionError("Accepted inconsistent snapshot")
