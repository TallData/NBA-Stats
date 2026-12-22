"""python features/pace.py nba.zip from sumitrodatta/nba-aba-baa-stats"""
import pandas as pd
import sys,zipfile,json,re
from pathlib import Path
z=zipfile.ZipFile(sys.argv[1])
def read(name):
    return pd.read_csv(z.open(name+'.csv')).query("lg=='NBA' and 2006<=season<=2026")
def league(name):
    return read(name).query("team=='League Average'").set_index('season').sort_index()
a=league('Team Summaries')[['pace','o_rtg','x3p_ar']].copy()
a.x3p_ar*=100
a['pts']=league('Team Stats Per Game').pts_per_game
p=read('Player Totals')
p=p[~p.team.str.match(r'^[0-9]TM$|^TOT$',na=False)].groupby(['season','player_id'])[['mp','pts','fga','fta']].sum().reset_index()
p['ts']=50*p.pts/(p.fga+.44*p.fta)
for cutoff in [500,1000]:
    g=p[p.mp>=cutoff].groupby('season').ts
    a[str(cutoff)]=g.mean()
    a['n'+str(cutoff)]=g.count()
assert len(a)==21 and not a.isna().any().any()
print(a.iloc[[0,-1]],a.iloc[:10].mean(),a.iloc[10:20].mean(),a.pace.idxmax(),a.pace.max())
print(a[['pace','o_rtg','500']].round(2))
file=Path(__file__).with_suffix('.html')
if file.exists():
    file.write_text(re.sub('const data=.*', 'const data='+json.dumps(a.round(4).values.tolist()),file.read_text()))
