"""Research only. python scripts/defensive_index.py INPUT_DIR"""
import sys
import unicodedata
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

WEIGHTS = dict(events=.15, rebounding=.10, suppression=.20, rim=.15,
               onoff=.20, team=.05, versatility=.075, difficulty=.075)
OUT = Path("outputs/defense")


def key(name):
    return "".join(c for c in unicodedata.normalize("NFKD", name.lower()) if c.isalnum())


def percentile(x):
    return 100 * (x.rank() - 1) / (x.count() - 1) if x.count() > 1 else x*0 + 50


def matchups(file, opponents):
    pairs = pd.read_csv(file)
    pairs = pairs[pairs.POSS > 0].copy()
    pairs["name"] = pairs.defense_player.map(key)
    pairs["opp"] = pairs.offense_player.map(key)
    pairs = pairs.merge(opponents, on="opp", how="left", validate="m:1")
    by = pairs.groupby("name")
    total = by.POSS.sum()
    known = pairs.dropna(subset=["pos", "obpm"]).copy()
    # Discount small-sample opponent estimates toward league average.
    known["load"] = known.POSS * known.obpm * known.mp / (known.mp + 500)
    dist = known.groupby(["name","pos"]).POSS.sum().unstack(fill_value=0)
    shares = dist.div(dist.sum(axis=1), axis=0)
    entropy = -(shares*np.log(shares.where(shares>0))).sum(axis=1)/np.log(5)
    out = pd.DataFrame(dict(versatility=entropy, coverage=dist.sum(axis=1)/total,
                            matchup_poss=total, difficulty=known.groupby("name").load.sum()/dist.sum(axis=1)))
    return out[(out.coverage >= .90) & (out.matchup_poss >= 500)]


def shot_rates(shots):
    # Approximate attempts from per-game data. Remove rim contribution from overall.
    rim = shots.rim_attempts_defended * shots.gp
    attempts = shots.shots_defended * shots.gp
    nonrim = attempts - rim
    diff = shots.normal_fg_pct - shots.opp_fg_pct
    rim_diff = shots.rim_normal_fg_pct - shots.rim_fg_pct_allowed
    shots = shots.assign(rim=rim_diff * rim/(rim+100),
                         suppression=(diff*attempts-rim_diff*rim)/(nonrim+100))
    return shots[(rim>0) & (nonrim>0)]


def build(folder):
    with ZipFile(folder/"nba.zip") as z:
        def read(name):
            return pd.read_csv(z.open(name+".csv"))
        adv, teams, honors, all_totals = map(read, ["Advanced","Team Summaries","End of Season Teams","Player Totals"])
    adv = adv[adv.lg.eq("NBA")].copy()
    adv["name"] = adv.player.map(key)
    shots = pd.read_csv(folder/"shots")
    shots["name"] = shots.player_name.map(key)
    r = pd.read_csv(folder/"teamsR.csv")
    r = r[(r.season_type=="RS") & (r.poss>0)].dropna(subset=["raptor_onoff_defense"])
    r = r.assign(product=r.raptor_onoff_defense*r.poss).groupby(["season","player_id"])[["product","poss"]].sum()
    r["onoff"] = r["product"]/r.poss
    results = []
    for year in range(2018,2022):
        label = f"{year-1}-{year%100:02}"
        a = adv[adv.season==year].copy()
        multi = a.team.str.endswith("TM")
        stints = a[~multi].merge(teams[teams.season==year][["abbreviation","d_rtg"]],
                                 left_on="team",right_on="abbreviation",validate="m:1")
        team = -(stints.d_rtg*stints.mp).groupby(stints.player_id).sum()/stints.groupby("player_id").mp.sum()
        a = a[multi | ~a.player_id.duplicated(False)]
        a = a[~a.name.duplicated(False)].set_index("player_id")
        opponents = a[["name","pos","obpm","mp"]].rename(columns={"name":"opp"})
        match = matchups(folder/(label+".csv"), opponents)
        t = shot_rates(shots[shots.season==label])
        t = t[~t.name.duplicated(False)].set_index("name")
        d = a.join(t[["gp","rim","suppression"]],on="name").join(match,on="name")
        d = d.rename(columns={"team":"club"}).join(team.rename("team")).join(r.loc[year,["onoff","poss"]])
        d = d.join(r.loc[year+1,["onoff","poss"]].add_prefix("future_"))
        h = honors[(honors.season==year)&(honors.type=="All-Defense")]
        d["honor"] = d.index.isin(h.player_id)
        d = d[(d.mp>=500)&(d.g>=20)&(d.pos.isin(["PG","SG","SF","PF","C"]))].copy()
        d["rebounding"] = d.drb_percent
        # The original A+ comparison uses per-minute rates.
        totals = all_totals[all_totals.season==year]
        totals = totals[totals.team.str.endswith("TM") | ~totals.player_id.duplicated(False)]
        d = d.join(totals.set_index("player_id")[["stl","blk"]])
        d["stl_rate"],d["blk_rate"] = d.stl/d.mp,d.blk/d.mp
        rates = d.groupby("pos")[["stl_rate","blk_rate","rebounding"]].transform(percentile)
        d["events"] = (rates.stl_rate+rates.blk_rate)/2
        d["rebounding"] = rates.rebounding
        cohort = len(d)
        d["raw_onoff"] = d.onoff
        d = d[(d.poss>=500)&(abs(d.gp-d.g)<=3)].dropna(subset=list(WEIGHTS)).copy()
        for col in list(WEIGHTS)[2:]:
            d[col] = percentile(d[col])
        d["tdi"] = d[list(WEIGHTS)].dot(pd.Series(WEIGHTS))
        d["without_onoff"] = (d.tdi-.2*d.onoff)/.8
        d["rank"] = d.tdi.rank(ascending=False,method="min").astype(int)
        d["eligible"] = cohort
        d["season"] = label
        results.append(d.reset_index())
    return pd.concat(results,ignore_index=True)


def validate(data):
    assert np.isclose(sum(WEIGHTS.values()),1)
    assert not data.duplicated(["player_id","season"]).any()
    assert data[list(WEIGHTS)].apply(lambda col: col.between(0,100).all()).all()
    assert data.coverage.between(.90,1.000001).all()
    assert np.allclose(data.tdi, data[list(WEIGHTS)].dot(pd.Series(WEIGHTS)))
    assert np.allclose(data.without_onoff, data[list(WEIGHTS)].drop(columns="onoff").dot(
        pd.Series(WEIGHTS).drop("onoff"))/.8)
    # Average tied ranks. Avoid comparing the on/off component to itself.
    def rho(x,y):
        return x.rank().corr(y.rank())
    rows = []
    for season,g in data.groupby("season"):
        future = g[g.future_poss >= 500]
        variants = {"events":g.events, "tdi":g.tdi, "without_onoff":g.without_onoff}
        for col,w in WEIGHTS.items():
            if col != "onoff":
                variants["without_"+col] = (g.tdi-w*g[col])/(1-w)
        for name,v in variants.items():
            rows.append(dict(season=season,variant=name,n=len(g),returning=len(future),
                future_rho=rho(v.loc[future.index],future.future_onoff),
                same_year_rho=rho(v,g.raw_onoff) if name in ("events","without_onoff") else np.nan,
                all_defense=int(g.honor.sum()),top_10pct=int(g.loc[v.nlargest(len(g)//10).index,"honor"].sum())))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    data = build(Path(sys.argv[1]))
    checks = validate(data)
    OUT.mkdir(exist_ok=True)
    checks.to_csv(OUT/"validation.csv",index=False,float_format="%.6f")
    cols = ["season","rank","player_id","player","pos","tdi",*WEIGHTS,"without_onoff","coverage","matchup_poss"]
    data.sort_values(["season","rank"])[cols].to_csv(OUT/"ratings.csv",index=False,float_format="%.5f")
    print(data.groupby("season").agg({"player":"size","eligible":"first","honor":"sum"}))
