"""Offline Complete evaluation only. Run after exporting Classic and TDI."""
from pathlib import Path
import sys
import pandas as pd

out = Path("outputs/defense")
classic = pd.read_csv("outputs/tpvi2/all_seasons.csv")
key = pd.read_csv("data/modern/key.csv")
beta = pd.read_csv(out / "ratings.csv")
beta["year"] = beta.season.str[:4].astype(int)
sample = (beta.merge(key, left_on="player_id", right_on="sourceID", validate="m:1")
          .merge(classic, left_on=["bioID","year"], right_on=["playerID","year"], validate="1:1"))
assert len(sample) == len(beta)
r = pd.read_csv(sys.argv[1])
r = r[(r.season_type == "RS") & (r.poss > 0)].dropna(subset=["raptor_onoff_total","raptor_onoff_defense"])
# Source season is the end year. Target is the following season.
r["year"] = r.season - 2
r["overall"] = r.raptor_onoff_total * r.poss
r["defensive"] = r.raptor_onoff_defense * r.poss
future = r.groupby(["year","player_id"])[["overall","defensive","poss"]].sum()
future = future[future.poss >= 500]
sample = sample.join(future,on=["year","player_id"],how="inner")
rows = []
for year,g in sample.groupby("year"):
    for w in [0,.10,.15,.20]:
        score = (1-w)*g.hybrid + w*g.tdi
        rows.append(dict(start_year=year,weight=w,n=len(g),
                         total=score.rank().corr((g.overall/g.poss).rank()),
                         defensive=score.rank().corr((g.defensive/g.poss).rank())))
result = pd.DataFrame(rows)
assert len(result) == 16 and result.notna().all().all()
result.to_csv(out/"complete_trial.csv",index=False,float_format="%.6f")
print(result.groupby("weight").agg({"n":"sum","total":"mean","defensive":"mean"}))
