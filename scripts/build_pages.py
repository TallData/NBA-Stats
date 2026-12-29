"""Build the public GitHub Pages edition from reviewed Classic and TDI exports."""
import csv
import json
import shutil
import sys
from pathlib import Path

dest = Path(sys.argv[1])
dest.mkdir(exist_ok=True)
for source in [Path('app/www/lab.css'), Path('app/www/methods.html'), *Path('web').glob('*')]:
    if source.name in {"current.json","games.json"} and (dest / "slates.json").exists() and (dest / source.name).exists():
        continue
    if source.name == "index.html":
        from research import publish
        publish(dest)
        continue
    shutil.copy(source, dest)

def load(name, fields):
    with open('outputs/' + name + '.csv', encoding='utf-8') as file:
        return [{key: row[key] for key in fields.split()} for row in csv.DictReader(file)]

data = dict(
    audit=json.loads(Path('outputs/defense/audit.json').read_text()),
    seasons=load('tpvi2/all_seasons', 'playerID player_name year hybrid hybrid_rank'),
    careers=load('career_tpvi', 'playerID player_name seasons total average peak prime total_rank average_rank peak_rank prime_rank peak_year prime_start'),
    defense=load('defense/ratings', 'season player pos rank tdi events rebounding suppression rim onoff team versatility difficulty')
)
assert len(data['seasons']) == 19057 and len(data['defense']) == 1252
history = load('defense/history','tier season player pos rank tdi events rebounding team suppression rim onoff')
assert len(history) == 15864 + 4137 + 2862
data['defense'].extend({k:v for k,v in row.items() if v} for row in history)
stats = {(r['playerID'],r['year']):r for r in load('season_lines','playerID year tmID GP points rebounds assists')}
assert len(stats) == len(data['seasons'])
for row in data['seasons']:
    s = stats.pop((row['playerID'],row['year']))
    row['team'] = s['tmID']
    row['games'] = int(s['GP'])
    row['line'] = [round(int(s[k])/row['games'], 1) for k in ('points','rebounds','assists')]
(dest / 'ratings.json').write_text(json.dumps(data, separators=(',', ':')))
