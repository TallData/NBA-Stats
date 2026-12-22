"""Refresh embedded annual TPVI Classic leaders from the published export."""
import csv
import json
import re
from pathlib import Path

page = Path(__file__).with_name('pace.html')
with (page.parents[1] / 'outputs/tpvi2/all_seasons.csv').open(encoding='utf8') as f:
    rows = list(csv.DictReader(f))
leaders = []
for year in range(2000, 2026):
    pool = [row for row in rows if int(row['year']) == year]
    first = max(pool, key=lambda row: float(row['hybrid']))
    assert [r for r in pool if int(r['hybrid_league_rank']) == 1] == [first]
    leaders.append([first['player_name'], float(first['hybrid'])])
html, count = re.subn('const leaders=.*', 'const leaders=' + json.dumps(leaders, ensure_ascii=False), page.read_text())
assert count == 1
page.write_text(html)
