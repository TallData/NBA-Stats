import json
from pathlib import Path
from unittest.mock import patch
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import game_feed as feed

games=json.load(open('web/games.json'))
assert len(games)==len({g['id'] for g in games})>0
for game in games:
    for _,score,two,three,ft,efg in game['teams']:
        assert score==two+three+ft and 0<=efg<=150
    for text,valid in [('A0 F0',True),
                       ('SKIP',False),('A new claim with 98 fabricated points in the game.',False)]:
        item=dict(game)
        item.pop('analysis',None)
        with patch('local_writer.generate',return_value={'choices':[{'message':{'content':text}}]}):
            feed.enrich(item,'A test recap.', 'test')
        assert ('analysis' in item)==valid
