"""From repo root run python scripts/wemby.py. Seasons use starting year."""
import pandas as pd

old = pd.read_csv('data/Stats_Extended_Before_2013/basketball_players.csv', encoding='latin1', low_memory=False)
modern = pd.read_csv('data/modern/players.csv')
raw = pd.concat([old.query("lgID == 'NBA' and year < 2012"), modern])
raw = raw[raw.GP > 0]
debut = raw.groupby('playerID').year.min()
keys = ['playerID', 'year']
box = ['points','rebounds','assists','blocks']
totals = raw.groupby(keys)[box + ['GP','minutes']].sum()
rated = pd.read_csv('outputs/tpvi2/all_seasons.csv').query('year >= 1973')
df = rated.merge(totals.reset_index(), on=keys, validate='one_to_one')
df['season'] = df.year - df.playerID.map(debut)
df['availability'] = df.GP
stats = box + ['hybrid','availability']
rates = df[stats].copy()
rates[box] = rates[box].div(df.GP, axis=0)
group = rates.groupby(df.year)
z = (rates - group.transform('mean')) / group.transform('std')
pool = df[df.season.between(0,2)]
pool = pool.groupby('playerID').filter(lambda x: len(x)==3).sort_values(keys)
target = 'modern_wembavi01'
diff = z.loc[pool.index].set_index([pool.playerID,pool.season]).unstack()
sq = (diff - diff.loc[target])**2
names = pool.groupby('playerID').player_name.first()
for omit in [[],['availability'],['hybrid'],['blocks']]:
    order = sq.drop(columns=omit,level=0).mean(axis=1).sort_values()
    print(len(order),omit,names.loc[order.index[:6]].tolist())
    if omit:
        continue
    for pid in order.index[:6]:
        rows = pool[pool.playerID==pid]
        sums = rows.sum(numeric_only=True)
        print(names[pid],rows.year.min(),sums.GP, (sums[box+['minutes']]/sums.GP).round(5).tolist(),rows.hybrid.round(2).tolist(),sums.blocks,sums.minutes)
