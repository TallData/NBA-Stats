"""Build separate evidence tiers using the pinned inputs from fetch_defense.sh."""
from pathlib import Path
from zipfile import ZipFile
import sys
import pandas as pd

from defensive_index import key, percentile, shot_rates, WEIGHTS, OUT

BASE = ['events','rebounding','team']
TRACK = BASE + ['suppression','rim']
TIERS = {'Historical': BASE, 'Tracking': TRACK, 'On/off': TRACK + ['onoff']}


def build(folder):
    with ZipFile(folder/'nba.zip') as archive:
        adv, totals, teams, honors = [pd.read_csv(archive.open(f+'.csv')) for f in
            ['Advanced','Player Totals','Team Summaries','End of Season Teams']]
    shots = pd.read_csv(folder/'shots')
    shots['name'] = shots.player_name.map(key)
    rap = pd.read_csv(folder/'teamsR.csv')
    rap = rap[(rap.season_type=='RS') & (rap.poss>0)].dropna(subset=['raptor_onoff_defense'])
    rap = rap.assign(product=rap.raptor_onoff_defense*rap.poss).groupby(['season','player_id'])[['product','poss']].sum()
    rap['onoff'] = rap['product']/rap.poss
    results, audit = [], []
    for year in range(1974,2027):
        label = f'{year-1}-{year%100:02}'
        def nba(frame):
            return frame[(frame.season==year)&(frame.lg=='NBA')].copy()
        def unique(frame):
            return frame[frame.team.str.endswith('TM') | ~frame.player_id.duplicated(False)].set_index('player_id',verify_integrity=True)
        a = nba(adv)
        stints = a[~a.team.str.endswith('TM')].merge(nba(teams)[['abbreviation','d_rtg']],
            left_on='team',right_on='abbreviation',how='left',validate='m:1')
        assert stints.d_rtg.notna().all()
        team = -(stints.d_rtg*stints.mp).groupby(stints.player_id).sum()/stints.groupby('player_id').mp.sum()
        d = unique(a).rename(columns={'team':'club'}).join(team.rename('team'))
        d = d.join(unique(nba(totals))[['stl','blk']])
        d['name'] = d.player.map(key)
        d.loc[d.name.duplicated(False),'name'] = None
        d = d[(d.g>=20)&(d.mp>=500)&d.pos.isin(['PG','SG','SF','PF','C'])].copy()
        eligible = len(d)
        d = d.dropna(subset=['stl','blk','drb_percent','team']).copy()
        d['events'] = sum((d[k]/d.mp).groupby(d.pos).transform(percentile) for k in ['stl','blk'])/2
        d['rebounding'] = d.groupby('pos').drb_percent.transform(percentile)
        h = honors[(honors.lg=="NBA")&(honors.season==year)&(honors.type=='All-Defense')]
        d['honor'] = d.index.isin(h.player_id)
        t = shots[shots.season==label]
        t = shot_rates(t[~t.name.duplicated(False)]).set_index('name')
        d = d.join(t[['rim','suppression','gp']],on='name')
        d = d.join(rap[rap.index.get_level_values(0)==year].droplevel(0))
        d['season'] = label
        for tier, fields in TIERS.items():
            subset = d.dropna(subset=fields).copy()
            if 'rim' in fields:
                subset = subset[(subset.gp-subset.g).abs()<=3].copy()
            if 'onoff' in fields:
                subset = subset[subset.poss>=500].copy()
            if subset.empty:
                continue
            for col in fields[2:]:
                subset[col] = percentile(subset[col])
            w = pd.Series({k:WEIGHTS[k] for k in fields})
            subset['tdi'] = subset[fields].dot(w/w.sum())
            subset['rank'] = subset.tdi.rank(ascending=False,method='min').astype(int)
            subset['tier'] = tier
            results.append(subset.reset_index()[['tier','season','rank','player_id','player','pos','tdi']+fields])
            audit.append(dict(tier=tier,season=label,eligible=eligible,rated=len(subset),
                honors=int(subset.honor.sum()) if len(h) else None,top_decile_honors=int(subset.nlargest(len(subset)//10,'tdi').honor.sum()) if len(h) else None))
    return pd.concat(results,ignore_index=True),pd.DataFrame(audit)


if __name__=='__main__':
    data, audit = build(Path(sys.argv[1]))
    full = pd.read_csv(OUT/'ratings.csv')
    assert not data.duplicated(['season','tier','player_id']).any()
    for tier,fields in TIERS.items():
        d = data[data.tier==tier]
        assert d[fields].apply(lambda x:x.between(0,100).all()).all()
        overlap = d.merge(full,on=['season','player_id'],validate='1:1')
        print(tier,len(d),d.season.nunique(),len(overlap),overlap.tdi_x.rank().corr(overlap.tdi_y.rank()))
    data.sort_values(['tier','season','rank']).to_csv(OUT/'history.csv',index=False,float_format='%.5f')
    audit.to_csv(OUT/'coverage.csv',index=False)
