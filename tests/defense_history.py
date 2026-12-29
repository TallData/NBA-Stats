"""Check coverage and reconstruct each reduced rating from exported factors."""
import sys
sys.path.insert(0,'scripts')
import numpy as np
import pandas as pd
from defense_history import OUT, WEIGHTS, TIERS

data = pd.read_csv(OUT/'history.csv')
full = pd.read_csv(OUT/'ratings.csv')
audit = pd.read_csv(OUT/'coverage.csv')
assert len(full)==1252 and not data.duplicated(['tier','season','player_id']).any()
for tier,(start,end) in zip(TIERS,[(1973,2025),(2013,2025),(2013,2021)]):
    d = data[data.tier==tier]
    fields = TIERS[tier]
    assert set(d.season)=={f'{y}-{(y+1)%100:02}' for y in range(start,end+1)}
    assert d[fields].apply(lambda x:x.between(0,100).all()).all()
    assert d[list(set(TIERS['On/off'])-set(fields))].isna().all().all()
    w = pd.Series({k:WEIGHTS[k] for k in fields})
    np.testing.assert_allclose(d.tdi,d[fields].dot(w/w.sum()),atol=.000011)
    counts = audit[audit.tier==tier].set_index('season')
    assert d.groupby('season').size().eq(counts.rated).all()
    assert counts.rated.le(counts.eligible).all()
    if tier=='Historical':
        assert counts.rated.eq(counts.eligible).all()
    for _,group in d.groupby('season'):
        assert group.tdi.is_monotonic_decreasing and group['rank'].min()==1
    overlap = d.merge(full,on=['season','player_id'],validate='1:1')
    assert len(overlap)==len(full)
    print(tier,len(d),round(overlap.tdi_x.rank().corr(overlap.tdi_y.rank()),3))
