# TallData Defensive Index · research version 0.1

## Historical coverage study

[Season coverage](coverage.csv) · [Reduced model ratings](history.csv)

Compare within a season and model. The original eight-factor beta remains unchanged. These research variants retain the relative weights of included factors, dividing by their sum. They do not impute missing statistics.

| Model | Seasons | Rated / eligible | Included factors | Agreement with full |
|---|---|---:|---|---:|
| Historical | 1973–74 to 2025–26 | 15,864 / 15,864 | Events, defensive rebounding, team | .611 |
| Tracking | 2013–14 to 2025–26 | 4,137 / 4,669 | Historical plus rim and non-rim defense | .900 |
| Tracking + on/off | 2013–14 to 2021–22 | 2,862 / 3,193 | Tracking plus defensive RAPTOR on/off | .980 |

Agreement is pooled Spearman correlation across the same 1,252 overlapping player-seasons. Shared inputs inflate agreement. These are descriptive comparisons, not independent validation. Counts overlap across models. Historical coverage begins with recorded steals and blocks. The 2026–27 season is incomplete. Missing award records cannot establish absence of recognition.

Run the pinned fetch script below, then `python scripts/defense_history.py INPUT_DIR` and `python tests/defense_history.py`.

## Original eight-factor study

[Season rankings and eight components](ratings.csv) · [Validation by season](validation.csv) · [Implementation](../../scripts/defensive_index.py)

**Decision.** Prioritize defensive research and retain the existing TPVI candidates. These are experimental single-season ratings covering 1,252 of 1,413 eligible player-seasons in the four seasons with overlapping sources. Do not substitute zeros or extrapolate to other eras.

| Season | Rated / eligible | Highest score | Index | Next-year correlation, events → full |
|---|---:|---|---:|---:|
| 2017–18 | 305 / 353 | Anthony Davis | 89.95 | .242 → .302 |
| 2018–19 | 311 / 361 | Giannis Antetokounmpo | 88.35 | .185 → .320 |
| 2019–20 | 306 / 337 | LeBron James | 84.59 | .187 → .243 |
| 2020–21 | 330 / 362 | Ben Simmons | 87.59 | .204 → .232 |

## How the score works

All components use season percentiles from 0 to 100 with average ranks for ties. The weighted sum is an index, not a probability. These proposed weights have not been fitted to the validation outcomes.

| Input | Weight | Measurement |
|---|---:|---|
| Steals and blocks | 15% | Equal parts per-minute steal and block percentiles within PG, SG, SF, PF or C |
| Defensive rebounding | 10% | Defensive rebound percentage within the same listed position |
| Opponent shooting suppression | 20% | Estimated normal minus actual opponent FG% outside six feet. Subtract the rim contribution from overall attempts and expected misses to avoid double counting |
| Rim protection | 15% | Normal minus actual opponent FG% inside six feet. Captures contest outcomes but misses deterrence |
| Defensive on/off | 20% | FiveThirtyEight RAPTOR regular-season on/off defense, possession-weighted across teams |
| Team defense | 5% | Lower team points allowed per 100 possessions, minutes-weighted over team stints |
| Versatility | 7.5% | Entropy of matchup possessions across five opponent positions divided by log(5). Measures variety of assignments, not success against each |
| Matchup difficulty | 7.5% | Possession-weighted opponent offensive BPM, multiplied per opponent by minutes / (minutes + 500) to temper small samples |

Shot rates use approximate season attempts from per-game rates times games and shrink each gap toward zero by attempts / (attempts + 100). These constants are provisional. Difficulty and versatility measure assignment context and can reward coaching schemes. Team and on/off measures can overlap. Position labels can change the comparison group.

The initial pool requires 500 minutes, 20 games and a recognized position. Position percentiles use this pool. Other percentiles use the complete sample. We require at least 500 matchup possessions, at least 90% matched opponent possessions, 500 RAPTOR possessions, positive estimated attempts in both zones and complete components. Tracking games must be within three games of season totals. We use source IDs where shared and normalized names otherwise, excluding ambiguous totals names. Trades use aggregate player rows and weighted team context. Missing data can select for healthier, higher-minute players.

## Evidence and limits

On the same 1,120 returning players' seasons with at least 500 following-season possessions, mean annual Spearman correlation with next-year defensive on/off rose from .204 for position-relative events to .274 for the full index. Current-year on/off persistence is part of this result. With on/off removed and remaining weights rescaled, the correlation was .227. That version also reached .391 against same-year on/off versus .244 for events. Same-year comparisons are deliberately blank for every variant containing on/off.

The top tenth captured 28 of 38 matched All-Defensive selections versus 17 for events. Omitting non-rim suppression increased future correlation to .287 but reduced recognition to 25 of 38. Omitting rim protection lowered both to .259 and 24 of 38. Each omission rescales the remaining weights. Four years, repeated players, award voting, limited tracking and a shared on/off source make these preliminary checks. There is no independent clearance for replacing the TPVI defensive component.

## Next validation

1. Freeze this snapshot. Extend matchup coverage beyond 2020–21 and audit exclusions and position labels.
2. Check against an independently built possession-level defensive adjusted plus-minus on untouched seasons, with uncertainty estimates clustered by player. Compare events, on/off alone, full index and each omission.
3. Test contest shrinkage, role and minutes bias, rim deterrence and opponent quality. Compare changes to TPVI ranks by role and era before any integration. Keep historical TPVI intact where tracking is absent.

## Reproduction

From the repository root with Python 3.12, pandas 2.2 and NumPy, use a dedicated input directory.

```sh
bash scripts/fetch_defense.sh /tmp/tdi-inputs
python scripts/defensive_index.py /tmp/tdi-inputs
python -m unittest discover -s tests -p 'test_defensive_index.py'
```

The downloader checks [snapshot hashes](sources.sha256). If an upstream latest release changes, retrieve the matching snapshot before comparing outputs. Inputs are [Sumitro Datta's Basketball Reference data](https://www.kaggle.com/datasets/sumitrodatta/nba-aba-baa-stats), [FiveThirtyEight RAPTOR](https://github.com/fivethirtyeight/data/tree/master/nba-raptor), [Michael Altschuler's NBA matchup archive](https://github.com/altschm1/nba-matchup-data) and [Max Hostetter's NBA shot tracking cache](https://github.com/maxhostetter-eng/nba-defensive-shot-tracking-analysis). Only input statistics are used from the shot archive. Its composite score and ranks are excluded.

## Complete research trial

The standalone beta is available via `shiny::runApp("defense")`. The Classic dashboard also includes a TDI tab. Neither exposes Complete ratings.

Run `python scripts/complete_trial.py /tmp/tdi-inputs/teamsR.csv` after building the two snapshots. The [trial](complete_trial.csv) replaces 10%, 15% or 20% of Classic with TDI only for matched seasons. Among 1,120 returning observations, mean annual rank correlations with next-season overall on/off were .329 for Classic and .346, .352 and .360 for the three blends. Defensive correlations were −.006, .023, .039 and .057. TDI includes the same source's previous on/off signal. This is exploratory evidence of persistence over four seasons. No integration weight has been selected.
