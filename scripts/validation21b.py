"""Frozen finalist comparisons. Run via study21.py --blend."""
import numpy as np
import pandas as pd

MODELS = ["Classic","ACRT","A50R25","A25R50"]


def evaluate(d, read, modern, out):
    def save(x, name):
        x.to_csv(out/(name+".csv"), index=False, float_format="%.6f")

    keys = ["playerID","player_name"]
    career = []
    for m in MODELS:
        group = d.groupby(keys)[m]
        score = group.agg(["size","sum","mean"]).rename(columns={"size":"seasons","sum":"total","mean":"average"})
        score.loc[score.seasons<5,"average"] = np.nan
        for n, label in [(1,"peak"),(5,"prime")]:
            roll = group.rolling(n).mean().reset_index(level=[0,1],drop=True)
            ok = d.year - d.groupby(keys).year.shift(n-1) == n-1
            best = d.loc[ok,keys+["year"]].assign(value=roll[ok])
            best = best.loc[best.groupby(keys).value.idxmax()].set_index(keys)
            score[label] = best.value
            score[label+"_start"] = (best.year-n+1).astype("Int64")
        for label in ["total","average","peak","prime"]:
            score[label+"_rank"] = score[label].round(10).rank(method="min",ascending=False).astype("Int64")
        score["model"] = m
        career.append(score.reset_index())
    careers = pd.concat(career)
    save(careers,"career_comparison")
    ref = pd.read_csv("outputs/career_tpvi.csv").set_index("playerID")
    base = career[0].set_index("playerID")
    for col in ["total_rank","average_rank","peak_rank","prime_rank"]:
        assert np.allclose(base[col].astype(float),ref.loc[base.index,col],equal_nan=True),col
    # Affected positions, by start decade and year-specific rank.
    x = d.copy()
    x["decade"] = x.year//10*10
    x["era_role"] = x.role
    for m in MODELS:
        x[m+"_pct"] = x.groupby("year")[m].rank(pct=True)*100
        x[m+"_elite"] = (x[m+"_pct"]>90).astype(float)
    cols = MODELS+[m+s for s in ["_pct","_elite"] for m in MODELS]
    roles = x.groupby(["decade","role"])
    save(roles[cols].mean().assign(n=roles.size()).reset_index(),"era_fairness")
    # Shot profile and play-by-play data are diagnostic only.
    ids = ["year","player_id"]
    def join(s, cols):
        return x.merge(s[ids+cols],how="left",on=ids,validate="m:1")
    pbp = read("Player Play By Play")
    x = join(pbp,["points_generated_by_assists","net_plus_minus_per_100_poss","on_court_plus_minus_per_100_poss"])
    x = join(read("Advanced"),["usg_percent"])
    x = join(read("Player Totals"),["fg","x3p","fga","pts","ast"])
    shots = read("Player Shooting")
    zones = ["x0_3","x3_10","x10_16","x16_3p","x3p"]
    x = join(shots,["avg_dist_fga","percent_assisted_x2p_fg","percent_assisted_x3p_fg"]+
             [prefix+z+"_range" for z in zones for prefix in ("percent_fga_from_","fg_percent_from_")])
    x["unassisted"] = 1-((x.fg-x.x3p)*x.percent_assisted_x2p_fg.fillna(0)+x.x3p*x.percent_assisted_x3p_fg.fillna(0))/x.fg
    x.loc[((x.fg>x.x3p)&x.percent_assisted_x2p_fg.isna())|((x.x3p>0)&x.percent_assisted_x3p_fg.isna()),"unassisted"]=np.nan
    x["expected_efg"] = 0.
    for zone in zones:
        share = x["percent_fga_from_"+zone+"_range"]
        pct = x["fg_percent_from_"+zone+"_range"]
        attempts = (share*x.fga).where(pct.notna())
        league = (attempts*pct).groupby(x.year).transform("sum")/attempts.groupby(x.year).transform("sum")
        x["expected_efg"] += share*league*(1.5 if zone=="x3p" else 1)
    x["actual_efg"] = (x.fg+.5*x.x3p)/x.fga
    x["above_mix"] = x.actual_efg-x.expected_efg
    x["attempts36"] = x.fga*36/x.minutes
    x["creation_proxy"] = (x.points+2*x.assists)/(x.shot_tempo*x.minutes)
    x["recorded_creation"] = (x.pts+x.points_generated_by_assists)/(x.shot_tempo*x.minutes)
    off = pd.read_csv(modern).query("season_type=='RS'").dropna(subset=["raptor_onoff_offense"]).copy()
    off["year"] = off.season-1
    off["offense"] = off.raptor_onoff_offense*off.poss
    off = off.groupby(ids,as_index=False)[["offense","poss"]].sum()
    off["offense"] /= off.poss
    x = join(off,["offense"])
    x = x.rename(columns={"net_plus_minus_per_100_poss":"net_onoff","on_court_plus_minus_per_100_poss":"on_court"})
    profile = ["usg_percent","attempts36","avg_dist_fga","unassisted","expected_efg","actual_efg","above_mix"]
    pool = x[x.minutes>=1500].copy()
    pool["tough_mix"] = -pool.expected_efg
    for col in ["usg_percent","unassisted","tough_mix","above_mix"]:
        pool[col+"_pct"] = pool.groupby("year")[col].rank(pct=True)*100
    save(pool[keys+["year","role"]+profile+["usg_percent_pct","unassisted_pct","tough_mix_pct","above_mix_pct"]+MODELS].dropna(subset=["expected_efg"]),"shot_profiles")
    # Future comparisons require two qualifying seasons exactly one year apart.
    marks = ["offense","net_onoff","on_court","recorded_creation","bpm","obpm","vorp","ws"]
    future = pool[["playerID","year"]+marks].copy()
    future.year -= 1
    pair = pool.merge(future,on=["year","playerID"],suffixes=("","_next"),validate="1:1")
    results = []
    for lag,s in [(0,pool),(1,pair)]:
        for mark in marks:
            target = mark+("_next" if lag else "")
            cohort = s.dropna(subset=[target]).copy()
            cohort["outcome_year"] = cohort.year+lag
            for yr, sample in cohort.groupby("outcome_year"):
                variables = MODELS+["creation_proxy","CT","AT","ACT"]
                rho = sample[variables].corrwith(sample[target],method="spearman")
                results.append(dict(outcome=mark,lag=lag,year=yr,n=len(sample),**rho))
    annual = pd.DataFrame(results)
    save(annual,"validation_annual")
    annual["period"] = np.where(annual.year>=2018,"late","early")
    groups = annual.groupby(["lag","outcome","period"])
    summary = groups[variables].mean().assign(n=groups.n.sum(),years=groups.size(),first=groups.year.min(),last=groups.year.max())
    save(summary.reset_index(),"validation")

    # Previously unused outcome. Freeze the models and threshold before inspection.
    po = pd.read_csv(modern).query("season_type=='PO'").dropna(subset=["raptor_onoff_offense"]).copy()
    po["year"] = po.season-1
    po["po_off"] = po.raptor_onoff_offense*po.poss
    po = po.groupby(ids,as_index=False)[["po_off","poss","mp"]].sum()
    po["po_off"] /= po.poss
    test = pool.dropna(subset=ids).merge(po[po.mp>=200],on=ids,validate="1:1")
    samples = []
    for year,g in test.groupby("year"):
        samples.append(dict(year=year,n=len(g),**g[variables].corrwith(g.po_off,method="spearman")))
    hold = pd.DataFrame(samples)
    save(hold,"playoff_test")
    print(hold.round(3).to_string(index=False),hold.n.sum(),hold[variables].mean())
    # Resample entire outcome seasons together to preserve paired comparisons.
    rng = np.random.default_rng(2021)
    uncertainty = []
    for mark, sample in [("playoff_offense",hold)]+[
        ("next_"+m,annual.query("year>=2018 and lag==1 and outcome==@m")) for m in marks]:
        delta = sample[MODELS[1:]].sub(sample.Classic,axis=0).to_numpy()
        draws = delta[rng.integers(len(delta),size=(5000,len(delta)))].mean(axis=1)
        for j,model in enumerate(MODELS[1:]):
            uncertainty.append([mark,model,delta[:,j].mean(),*np.quantile(draws[:,j],[.025,.975])])
    save(pd.DataFrame(uncertainty,columns=["target","model","delta_vs_classic","low","high"]),"validation_intervals")
    report = ["# Career leaders by model","Each model selects its own peak and five consecutive rated seasons. ACRT is 2.1. [All player scores, ranks and starting years](career_comparison.csv)"]
    for label in ["total","average","peak","prime"]:
        report.extend(["## "+label.title(),"| Rank | Classic | 2.1 | A50R25 | A25R50 |","|---|---|---|---|---|"])
        rows = [frame.sort_values(label+"_rank").head(20) for frame in career]
        for i in range(20):
            cells = [f"{q.iloc[i].player_name} ({q.iloc[i][label]:.2f})" for q in rows]
            report.append("| "+str(i+1)+" | "+" | ".join(cells)+" |")
    (out/"careers.md").write_text("\n".join(report)+"\n")
