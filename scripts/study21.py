"""Run from repository root after prepare21.R. See outputs/tpvi21/README.md."""
from pathlib import Path
from itertools import product
import sys, zipfile
import numpy as np
import pandas as pd

blend = sys.argv[-1] == "--blend"
base, archive, modern = sys.argv[1:-1] if blend else sys.argv[1:]
out = Path("outputs/tpvi21b" if blend else "outputs/tpvi21")
out.mkdir(exist_ok=True)
def save(frame,name):
    frame.to_csv(out/(name+".csv"),index=False,float_format="%.7f")
def read(name):
    x=pd.read_csv(zipfile.ZipFile(archive).open(name+".csv"),low_memory=False)
    x=x[x.lg.eq("NBA")].copy()
    x["year"]=x.season-1
    ids=["player_id","year"]
    x=x[~x.duplicated(ids,False)|x.team.str.endswith("TM")]
    assert not x.duplicated(ids).any()
    return x

d=pd.read_csv(base)
t=read("Player Totals").rename(columns=dict(g="GP",pts="points",trb="rebounds",ast="assists"))
keys=["year","GP","points","rebounds","assists"]
legacy=d[d.year<2012].copy()
legacy=legacy.merge(t[~t.duplicated(keys,False)][keys+["player_id"]],how="left",on=keys,validate="m:1")
legacy.loc[legacy.duplicated(keys,False),"player_id"]=None
# Recover discrepant season totals only for a one-to-one crosswalk anchored
# by an exact match in another year and a verified source row that year.
links=legacy[["playerID","player_id"]].dropna().drop_duplicates()
links=links[~links.playerID.duplicated(False)&~links.player_id.duplicated(False)]
candidate=legacy.playerID.map(links.set_index("playerID").player_id)
check=pd.MultiIndex.from_arrays([legacy.year,candidate]).isin(pd.MultiIndex.from_frame(t[["year","player_id"]]))
legacy["player_id"]=legacy.player_id.fillna(candidate.where(check))
new=d[d.year>=2012].merge(pd.read_csv("data/modern/key.csv").rename(columns=dict(bioID="playerID",sourceID="player_id"))[["playerID","player_id"]],on="playerID",validate="m:1")
ids=["year","player_id"]
d=pd.concat([legacy,new]).merge(t[ids+["pos"]],how="left",on=ids,validate="m:1")
d=d.merge(read("Advanced")[ids+["bpm","obpm","vorp","ws"]],on=ids,how="left",validate="m:1")
r=pd.read_csv(modern).query("season_type=='RS'").copy()
r["year"]=r.season-1
r["onoff"]=r.raptor_onoff_total*r.poss
r=r.dropna(subset=["onoff"]).groupby(ids,as_index=False)[["onoff","poss"]].sum()
r["onoff"]=r.onoff/r.poss
d=d.merge(r[ids+["onoff"]],on=ids,how="left",validate="m:1")
assert not d.dropna(subset=["player_id"]).duplicated(ids).any()
assert len(d)==19057 and not d.duplicated(["playerID","year"]).any()
d.loc[d.playerID=="johnsma02","player_name"]="Magic Johnson"
d["role"]=d.pos.str.split("-").str[0].where(lambda s:s.isin(["PG","SG","SF","PF","C"]),"Unknown")
y=d.year
def pct(x,groups=None):
    g=x.groupby(y if groups is None else groups)
    return 100*(g.rank()-1)/(g.transform("count")-1)
def hybrid(x):
    g=x.groupby(y)
    z=((x-g.transform("mean"))/g.transform("std")).fillna(0)
    return .5*pct(x)+25+10*z
exp=d.minutes*d.shot_tempo
passing=hybrid(d.assists/exp)
creation=hybrid((d.points+2*d.assists)/exp)
boards=d.rebounds/exp
relative=pct(boards,[y,d.role]).where(d.role.ne("Unknown") & d.groupby(["year","role"]).year.transform("size").ge(10),pct(boards))
shots=d.fgAttempted+.44*d.ftAttempted
actions=shots+d.assists+d.turnovers
rate=(d.turnovers/actions).where((y>=1977)&(actions>0))
# Expected turnover rate given actions per exposure and passing mix, within season.
residual=pd.Series(np.nan,index=d.index)
for _,s in d[rate.notna()].groupby("year"):
    i=s.index
    X=np.c_[np.ones(len(i)),actions[i]/exp[i],d.assists[i]/actions[i]]
    residual.loc[i]=rate[i]-X@np.linalg.lstsq(X,rate[i],rcond=None)[0]
security=(pct(-residual)-pct(-rate)).fillna(0)*.0425
reb=(relative-pct(boards))*np.where(rate.notna(),.1275,.17)
models=[]
for flags in product([0,1],repeat=4):
    a,c,b,u=flags
    name="".join(k for k,v in zip("ACRT",flags) if v) or "Classic"
    models.append(name)
    play=passing if a else d.playmaking
    delta=.17*(play-d.playmaking)
    if c:
        delta+=.16*creation-.075*d.scoring-.085*play
    d[name]=d.tpvi+delta+b*reb+u*security
if blend:
    models=["Classic","ACRT"]
    for a,b in product([25,37.5,50],[25,50,75]):
        name=f"A{a}R{b}"
        models.append(name)
        # CT includes creation and turnover corrections. The dedicated
        # passing weight after adding creation is 8.5%.
        d[name]=d.CT+.085*(a/50)*(passing-d.playmaking)+(b/100)*reb
        assert np.allclose(d[name],d.CT+(a/50)*(d.ACT-d.CT)+(b/100)*(d.ACRT-d.ACT))
metrics=["bpm","obpm","vorp","ws"]
d=d.sort_values(["playerID","year"]).reset_index(drop=True)
save(d[["playerID","player_name","year","role"]+models],"seasons")
print(len(d),d.role.value_counts().to_dict(),d.onoff.count())
def peaks(s,cols):
    g=s.groupby("playerID")
    ok=g.year.shift(2).eq(s.year-2)
    w=(s[cols]+g[cols].shift()+g[cols].shift(2))/3
    w=w.loc[ok].round(12)
    table=[]
    for m in cols:
        i=w[m].groupby(s.playerID).idxmax()
        p=s.loc[i,["playerID","player_name","year","role"]].copy()
        p["start"]=p.pop("year")-2
        p["score"]=w.loc[i,m]
        p["rank"]=p.score.rank(method="min",ascending=False).astype(int)
        p["model"]=m
        table.append(p.sort_values(["rank","playerID"]))
    return pd.concat(table,ignore_index=True)
focus=["johnsma02","nashst01","stockjo01","paulch01","curryst01","hardeja01","modern_jokicni01","modern_doncilu01","bryanko01"]
results=[]
intervals=[]
rng=np.random.default_rng(21)
for label,s,marks in [
    ("history",d,[]),
    ("matched",d[(d.year>=1973)&(d.minutes>=1500)].dropna(subset=metrics),metrics),
    ("onoff",d[d.minutes>=1500].dropna(subset=["onoff"]),["onoff"])]:
    p=peaks(s,models+marks)
    if blend:
        ref=pd.read_csv("outputs/tpvi21/"+label+"_peaks.csv")
        for model in ["Classic","ACRT"]:
            cols=["playerID","rank","start"]
            assert p.loc[p.model==model,cols].values.tolist()==ref.loc[ref.model==model,cols].values.tolist()
        x=s[["playerID","year","role"]+models+marks].copy()
        for metric in models+marks:
            x[metric+"_pct"]=100*x.groupby("year")[metric].rank(pct=True)
        fields=[m+"_pct" for m in models+marks]
        save(x.groupby("role")[models+fields].mean().reset_index(),label+"_positions")
        save(x.groupby([x.year//10*10,"role"])[fields].mean().reset_index(),label+"_decades")
    save(p,label+"_peaks")
    save(p[p["rank"]<=20],label+"_top20")
    f=p[p.playerID.isin(focus)].pivot(index="player_name",columns="model",values="rank")
    save(f.reset_index(),label+"_focus")
    print(label,len(s),s.year.min(),s.year.max(),len(p[p.model=="Classic"]))
    print(f[models+marks].to_string())
    wide=p.pivot(index="playerID",columns="model",values="score")
    assert not wide.isna().any().any()
    if label=="history":
        assert len(wide)==2083
        continue
    for mark in marks:
        top=set(wide[mark].nlargest(20,keep="all").index)
        for m in models:
            annual=s.groupby("year")[[m,mark]].corr(method="spearman").loc[(slice(None),m),mark]
            results.append([label,mark,m,len(wide),wide[m].corr(wide[mark],method="spearman"),
                            len(top & set(wide[m].nlargest(20).index)),annual.mean()])
        from scipy.stats import rankdata
        cols=models if blend else ["Classic","ACRT"]
        data=wide[cols+[mark]].to_numpy()
        boot=[]
        for _ in range(10):
            z=rankdata(data[rng.integers(0,len(data),size=(100,len(data)))],axis=1)
            z=(z-z.mean(1,keepdims=True))/z.std(1,keepdims=True)
            if blend:
                boot.extend((z[:,:,:-1]*z[:,:,[-1]]).mean(1))
            else:
                boot.extend(((z[:,:,1]-z[:,:,0])*z[:,:,2]).mean(1))
        if blend:
            z=np.array(boot)
            for j in [0,1]:
                for i in range(2,len(models)):
                    intervals.append([mark,models[i],models[j],*np.quantile(z[:,i]-z[:,j],[.025,.975])])
            continue
        intervals.append([mark,*np.quantile(boot,[.025,.975])])
save(pd.DataFrame(intervals,columns=["benchmark"]+(["variant","baseline"] if blend else [])+["lower","upper"]),"paired_delta")
res=pd.DataFrame(results,columns=["pool","benchmark","model","players","peak_rho","overlap20","annual_rho"])
save(res,"agreement")
print(res[res.model.isin(["Classic","ACRT"])].round(4).to_string(index=False))

# Render side-by-side comparisons from the same ranking files.
def md(frame):
    return "\n".join("| " + " | ".join(map(str,row))+" |" for row in
                     [frame.columns,["---"]*len(frame.columns),*frame.values.tolist()])
if blend:
    from validation21b import evaluate
    evaluate(d,read,modern,out)
    from report21b import render
    render(out,models,res,md)
    sys.exit()
report=[]
for pool,title,cols in [
    ("history","All-time peaks",["Classic","ACRT"]),
    ("matched","Matched since 1973–74",["Classic","ACRT"]+metrics),
    ("onoff","RAPTOR on/off period",["Classic","ACRT","onoff"])]:
    q=pd.read_csv(out/(pool+"_top20.csv"))
    compare={}
    for m in cols:
        v=q[q.model==m]
        assert len(v)>=20
        entries=[f"{n} ({y}–{str(y+3)[-2:]}, {z:.2f})" for n,y,z in zip(v.player_name,v.start,v.score)]
        compare[m]=[" / ".join(e for e,rk in zip(entries,v["rank"]) if rk==j) or "—" for j in range(1,21)]
    report.extend(["## "+title,"Years show the first season’s start and last season’s end. Scores are three-season means in each metric’s own units.",
                   md(pd.DataFrame({"Rank":range(1,21),**compare})),
                   "### Selected players",md(pd.read_csv(out/(pool+"_focus.csv"))[["player_name"]+cols])])
report.extend(["## Rank correlations across all variants",md(res.pivot(index="model",columns="benchmark",values="peak_rho").round(4).reset_index())])
(out/"rankings.md").write_text("\n\n".join(report)+"\n")
