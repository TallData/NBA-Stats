"""Audit frozen TDI exports. Run after fetch_defense.sh, passing its input folder."""
import sys
import json
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd
from defensive_index import OUT, key

folder=Path(sys.argv[1])
with ZipFile(folder/'nba.zip') as z:
    def read(name):
        return pd.read_csv(z.open(name+'.csv'))
    a,h,v=map(read,['Advanced','End of Season Teams','Player Award Shares'])
a=a[(a.lg=='NBA') & (a.season<=2026)].copy()
a=a[a.team.str.endswith('TM')|~a.duplicated(['season','player_id'],False)].copy()
a['name']=a.player.map(key)
a.loc[a.duplicated(['season','name'],False),'name']=None
h=h[(h.lg=='NBA')&(h.type=='All-Defense')]
v=v[(v.award=='nba dpoy')&v.winner]
# NBA.com histories, season ending 2026 (the pinned awards files end in 2025).
honors='Victor Wembanyama|Chet Holmgren|Ausar Thompson|Rudy Gobert|Derrick White|Scottie Barnes|Cason Wallace|Bam Adebayo|OG Anunoby|Dyson Daniels'.split('|')
last=a[(a.season==2026)&a.player.isin(honors)]
assert len(last)==10
h=pd.concat([h,last])
v=pd.concat([v,last[last.player==honors[0]]])
r=pd.read_csv(folder/'teamsR.csv')
r=r[(r.season_type=='RS')&(r.poss>0)].dropna(subset=['raptor_onoff_defense'])
r=r.assign(product=r.raptor_onoff_defense*r.poss).groupby(['season','player_id'])[['product','poss']].sum()
r['raptor']=(r['product']/r.poss).where(r.poss>=500)
shots=pd.read_csv(folder/'shots')
shots['name']=shots.player_name.map(key)
shots['season']=shots.season.str[:4].astype(int)+1
shots=shots[~shots.duplicated(['name','season'],False)]
a=a.join(r.raptor,on=['season','player_id']).merge(shots[['season','name','def_rating','gp']],how='left',on=['season','name'],validate='m:1')
a['rating']=-a.def_rating.where((a.gp-a.g).abs()<=3)
a=a[(a.mp>=500)&(a.g>=20)].copy()
a['year']=a.season-2
d=pd.concat([pd.read_csv(OUT/'history.csv'),pd.read_csv(OUT/'ratings.csv').assign(tier='Full')])
d['year']=d.season.str[:4].astype(int)
d=d.merge(a[['year','player_id','raptor','rating','dbpm']],how='left',on=['year','player_id'],validate='m:1')
# External on-court outcome, explicitly distinct from a player-only effect.
pbp=[]
for y in (2019,2021):
    f=folder/'impact'/f'{y}.json'
    b=pd.DataFrame(json.loads(f.read_text())['multi_row_table_data'])
    b['name']=b.Name.map(key)
    b=b[~b.name.duplicated(False)&(b.DefPoss>=500)].copy()
    b['pbp']=-100*b.OpponentPoints/b.DefPoss
    roster=a[(a.season==y+1)&~a.team.str.endswith('TM')].dropna(subset=['name'])
    pairs=roster.merge(b[['name','pbp']],on='name',validate='1:1')
    pbp.append(pairs.assign(year=y)[['year','player_id','pbp']])
d=d.merge(pd.concat(pbp),how='left',on=['year','player_id'],validate='m:1')
d['group']=d.pos.map(dict(PG='Guards',SG='Guards',SF='Wings',PF='Wings',C='Centers'))
d['decade']=d.year//10*10
d['top']=d['rank']<=d.groupby(['tier','season']).tdi.transform('size')//10
d['pct']=d.groupby(['tier','season']).tdi.rank(pct=True)*100
set_h=set(zip(h.season,h.player_id))
d['honor']=[(year+1,pid) in set_h for year,pid in zip(d.year,d.player_id)]
def rho(g,col):
    f=g.dropna(subset=[col])
    return round(f.tdi.rank().corr(f[col].rank()),3) if len(f)>=20 else None

rows=[]
awards=[]
for (tier,season),g in d.groupby(['tier','season']):
    y=int(g.year.iloc[0])+1
    winners=v[v.season==y]
    assert len(winners)==int(y>=1983)
    picks=h[h.season==y]
    assert 10<=len(picks)<=12 and len(picks.player_id.unique())==len(picks)
    winner=winners.player.iloc[0] if len(winners) else ''
    rank=g[g.player_id.isin(winners.player_id)]['rank']
    for player in picks.itertuples():
        found=g[g.player_id==player.player_id]
        awards.append(dict(tier=tier,season=season,player=player.player,rank=int(found['rank'].iloc[0]) if len(found) else None))
    rec=dict(tier=tier,season=season,decade=int(g.decade.iloc[0]),rated=len(g),winner=winner,
             dpoy=int(rank.iloc[0]) if len(rank) else None,awards=len(picks),covered=int(g.honor.sum()),hits=int((g.honor & g.top).sum()))
    for col in ['raptor','rating','dbpm','pbp']:
        rec[col]=rho(g,col)
        rec[col+'_n']=int(g[col].count())
    rows.append(rec)
result=pd.DataFrame(rows)
result.to_csv(OUT/'checks.csv',index=False)
def groups(frame,keys):
    return frame.groupby(keys+['group']).agg(n=('top','size'),top=('top','sum'),mean=('pct','mean'),selected=('honor','sum')).reset_index().round(2)
bygroup=groups(d,['tier','season'])
byera=groups(d,['tier','decade'])
byera.to_csv(OUT/'position_era.csv',index=False)
summary=[]
for tier,g in result.groupby('tier'):
    entry=dict(tier=tier,winners=int(g.winner.ne('').sum()),ranked=int(g.dpoy.count()),top10=int((g.dpoy<=10).sum()),
               hits=int(g.hits.sum()),covered=int(g.covered.sum()),awards=int(g.awards.sum()))
    for col in ['raptor','rating','dbpm','pbp']:
        entry[col]=round(g[col].mean(),3)
        entry[col+'_years']=int(g[col].count())
    summary.append(entry)
    print(entry)
print(groups(d,['tier']).to_string(index=False))
common=d[d.groupby(['season','player_id']).tier.transform('size')==4].copy()
assert not common.duplicated(['season','player_id','tier']).any()
matched=[]
for tier,g in common.groupby('tier'):
    rec=dict(tier=tier,n=len(g))
    for col in ['raptor','rating','dbpm','pbp']:
        rec[col]=round(np.nanmean([rho(sub,col) if sub[col].count()>=20 else np.nan for _,sub in g.groupby('season')]),3)
    matched.append(rec)
print(matched)
payload=dict(matched=matched,seasons=result.to_dict('records'),positions=bygroup.to_dict('records'),eras=byera.to_dict('records'),awards=awards,summary=summary)
(OUT/'audit.json').write_text(json.dumps(payload,ensure_ascii=False,allow_nan=True).replace('NaN','null'))
