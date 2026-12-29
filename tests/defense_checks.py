import json
from pathlib import Path
data=json.loads(Path('outputs/defense/audit.json').read_text())
assert len(data['seasons'])==79
assert len(data['matched'])==4
for row in data['seasons']:
    def same(r):
        return (r['season'],r['tier'])==(row['season'],row['tier'])
    groups=list(filter(same,data['positions']))
    awards=list(filter(same,data['awards']))
    assert sum(x['n'] for x in groups)==row['rated']
    assert len(awards)==row['awards']
    assert sum(x['rank'] is not None for x in awards)==row['covered']
    assert sum(0<(x['rank'] or 0)<=row['rated']//10 for x in awards)==row['hits']
    assert bool(row['winner'])==(row['season']>='1982-83')
    for col in ['raptor','rating','dbpm','pbp']:
        assert row[col] is None if row[col+'_n']<20 else -1<=row[col]<=1
    if row['season']=='2025-26':
        assert row['winner']=='Victor Wembanyama' and row['awards']==10
        assert all(row[col] is None for col in ['raptor','rating','dbpm'])
