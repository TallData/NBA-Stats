# NBA Legacy Lab

[Open the public NBA Legacy Lab](https://talldata.github.io/NBA-Stats/) · [This season](https://talldata.github.io/NBA-Stats/nba.html#current) · [TDI Beta](https://talldata.github.io/NBA-Stats/nba.html#defense)

The GitHub Pages edition runs in the browser from published rankings. It includes season search, career rankings, head-to-head comparisons, defensive factors and decade counts. Run Shiny for advanced filters, downloads, plots and All-Star models. Build Pages with `python3 scripts/build_pages.py /tmp/nba-site` and serve with `python3 -m http.server 8000 --directory /tmp/nba-site`. Rebuild the gh-pages branch after changing exports or web assets.

NBA Legacy Lab is an R Shiny app for comparing players across eras, exploring the TallData Player Value Index, and finding standout seasons that went without All-Star recognition.

**Analysis status** — This retrospective analysis uses full-season totals and recorded NBA All-Star game appearances. Selected players who missed the game can appear in the candidate list.

**Topics:** `r`, `nba`, `sports-analytics`, `shiny`, `data-visualization`

## Release candidates

- **TPVI 2.0 Classic** is the default. Season and career rankings, player comparisons and charts share Candidate A. The [ranking audit](outputs/tpvi2/final/README.md) records why the same formula is used across eras.
- **[TDI Beta](outputs/defense/README.md)** is available at `/?view=defense` and independently via `shiny::runApp("defense")`. For a standalone container use `docker run --rm -p 3838:3838 nba-legacy-lab R -e "shiny::runApp('defense',host='0.0.0.0',port=3838)"`.
- **TPVI Complete** remains offline pending independent validation. The [research trial](outputs/defense/complete_trial.csv) covers only the seasons with both scores.
- **Internal benchmarks** include Candidate B with matched dispersion and the PER-inspired approximation. Neither is selectable in the public dashboard.

### Rating change policy

Classic 2.0 weights are frozen. Each proposed revision needs a version, reproducible before/after results, held-out evidence and a documented review of positional and era differences, missing data and ranking sensitivity. No individual bonuses or quotas. Validate Complete using independently produced lineup data from new seasons and account for repeated players. Preserve the current release and research references for comparison.

## Project Goals

- Build a clean historical NBA analytics dataset from player, team, playoff, award, Hall of Fame, and All-Star tables.
- Create a branded value metric that compares players within their own era.
- Predict All-Star selections from production, efficiency, minutes, and team-share signals.
- Surface high-value non-selections in a shareable "Who should have been an All-Star?" view.
- Package the analysis into NBA Legacy Lab, a Shiny app that feels like an interactive sports analytics product.

## Data

The **Careers** tab compares Classic totals, averages (five rated seasons minimum), single-season peaks and the best five consecutive qualifying seasons. Each qualifying season counts once. [Download the full career table](outputs/career_tpvi.csv). The first and last years in this table are qualifying season start years.

### Regular-season data through 2025–26

- `data/modern/` contains 2012–13 through 2025–26 regular-season team and player totals from [Sumitro Datta’s NBA, ABA & BAA Stats](https://www.kaggle.com/datasets/sumitrodatta/nba-aba-baa-stats) (Basketball Reference via Kaggle, CC0). The app uses the committed snapshot offline.
- Source years are end years. The importer excludes the ongoing 2026–27 season and combined trade rows, checks all 30 teams and reconciles every team’s points to player stints. Known ID changes are mapped to historical IDs. Modern debuts use a separate ID namespace. The key stores the latest listed name and position.
- Recognition coverage differs from stats coverage. Modern All-Star selections are not game appearances. Modern appearance and Hall of Fame labels remain unknown and the historical classifier excludes those seasons.

To rebuild from the December 2026 snapshot, use the archive with SHA-256 `609982ccc316ebe60cf98289715aa61e313f64d03da6776d040820aad8dfe8b9`. The latest download may change.

```sh
curl -fL https://api.kaggle.com/v1/datasets/download/sumitrodatta/nba-aba-baa-stats -o /tmp/nba.zip
python3 scripts/import_modern.py /tmp/nba.zip
Rscript tests/seasons.R
Rscript scripts/export_careers.R
Rscript scripts/export_visuals.R
```

### Legacy sources

- `data/Stats_Extended_Before_2013/` contains CSV files for historical NBA player, team, coach, award, playoff, Hall of Fame, draft, and All-Star records.
- `data/Stats_Extended_2013_Beyond/` contains Excel files with player totals, per-game, per-36, per-100, and advanced statistics for 2013-14 and 2014-15.

Core historical files include:

- `basketball_master.csv`: player biographical/player key data
- `basketball_players.csv`: player season statistics
- `basketball_teams.csv`: team season statistics
- `basketball_awards_players.csv`: player award records
- `basketball_player_allstar.csv`: All-Star records
- `basketball_hof.csv`: Hall of Fame records
- `basketball_series_post.csv`: playoff series records

### Historical data checks

The Shiny app and model export share [R/seasons.R](R/seasons.R). Run `Rscript tests/seasons.R` from the project root to validate the bundled data.

- Each year denotes the start of the season. The legacy CSVs cover 1946–47 through 2011–12. The later spreadsheets are separate.
- We combine NBA team stints before calculating rates. For traded players, team shares use full-season team totals weighted by games played for each team. Players who crossed conferences appear under Multiple.
- The All-Star file contains game appearances. We reconcile historical ID differences, including the shared Johnson ID. Years without NBA game records (1946–49, 1998 and 2010 onward) remain visible as Unknown and are excluded from modeling. A year with records can still have incomplete coverage.

## TallData Player Value Index (TPVI)

TPVI 2.0 Classic uses a weighted composite. Scoring is half seasonal percentile and half (50 + 20 × seasonal sample z-score) of the same tempo-adjusted scoring rate. No clipping is applied. The scoring component can exceed 100. The index is not an overall percentile. **Best season per player** is an optional display filter applied after scoring.

Scores start in 1951–52. Eligibility requires 20 games, 10 minutes per game, valid true shooting and positive team shooting tempo. The comparison pool is fixed before dashboard filters. Percentiles use average ranks for ties. The original percentile-only model remains reproducible via build_seasons. Use classic_seasons for published scores.

| Component | Initial | Current | Input and rationale |
|---|---:|---:|---|
| Scoring | 25% | 15% | Points per minute adjusted for team shooting tempo. Limits rewards for extra opportunities. |
| Efficiency | 20% | 22⅔% | True shooting percentage captures points per shooting opportunity. |
| Playmaking | 15% | 17% | Assists per tempo-adjusted minute credit shot creation. |
| Possession | 15% | 17% | Rebounds per tempo-adjusted minute. From 1977–78, blend 75% rebound percentile with 25% ball security percentile where available. |
| Responsibility | 15% | 17% | Minutes per game approximate rotation workload without directly reusing scoring. Coaching decisions still affect this measure. |
| Availability | 10% | 11⅓% | Games played relative to peers in the same season, including shortened schedules. |

Tempo uses team shooting opportunities per player-minute as described below. Ball security ranks lower turnovers per involvement higher. Involvements approximate FGA + 0.44 × FTA + assists + turnovers. Earlier possession scores use rebounding alone, so comparisons across the change in coverage need care.

### Historical validation of the earlier percentile-only formula

We tested the initial weights and then reduced scoring to 15%, distributing the balance proportionally. This improved agreement with both regular-season WAR and total RAPTOR across both periods while retaining the same MVP result. The evaluation is exploratory. Both periods informed the choice, so neither is an untouched test set.

| Variant | MVP in top five out of 57 | All-Star appearances among top 24 | WAR correlation 1976–99 | WAR correlation 2000–11 |
|---|---:|---:|---:|---:|
| Provisional TPVI | 40 | 63.7% | .819 | .798 |
| Initial weights | 40 | 64.2% | .780 | .756 |
| Team production share instead of minutes per game | 40 | 61.5% | .810 | .782 |
| Remove responsibility and rescale | 41 | 55.9% | .763 | .750 |
| Internal PER-inspired benchmark | 45 | 63.4% | .681 | .634 |

- **External comparison.** We matched 10,471 of 10,810 overlapping seasons by unique exact name and season, converting end years to start years. Spearman correlations with total RAPTOR were .755 and .743 versus .652 and .604 for the benchmark. FiveThirtyEight is an external source but shares box-score inputs. WAR also rewards minutes. Neither measure establishes causal impact. All-Star comparisons exclude unknown years and measure appearances.
- **Overlap.** Scoring correlates .62 with the original team production share percentile and .51 with minutes per game. Role and availability correlate .47. Playmaking and possession correlate −.64. Removing scoring entirely raised pooled WAR correlation from .811 to .837. We retain scoring as a distinct basketball contribution pending independent testing.
- **Position.** Using the first listed position, centers averaged 49.4, forwards 50.1 and guards 50.2. Their respective shares reaching the overall top decile were 12.6%, 10.3% and 8.7%. Nine seasons lacked position. Similar means do not establish parity at the top.
- **Defense.** A separate trial assigned 5% each to steal and block rates per minute, retaining 90% TPVI. Defensive RAPTOR correlation rose from .247 to .318 in 1977–99 and .160 to .227 in 2000–11. These events miss positioning and deterrence. The trial stays outside the main score until coverage and broader defensive evidence improve.
- **Next test.** Keep the weights frozen while testing 2012–13 onward with new seasons and lineup-based impact data. Compare position and era gaps again. Player identities and top-20 diversity are diagnostic only.

Reproduce with the [FiveThirtyEight historical RAPTOR file](https://github.com/fivethirtyeight/data/tree/master/nba-raptor) and the bundled NBA data. The app does not download external data.

```sh
curl -fL https://raw.githubusercontent.com/fivethirtyeight/data/master/nba-raptor/historical_RAPTOR_by_player.csv -o /tmp/raptor.csv
Rscript scripts/validate_tpvi.R /tmp/raptor.csv
```

## Internal PER-inspired benchmark

This custom rating borrows the 15-point league average from PER and uses a simplified Game Score formula. It is not official PER.

1. Compute points + 0.4 × made field goals − 0.7 × field goal attempts − 0.4 × missed free throws + 0.45 × rebounds + 0.7 × assists − 0.4 × personal fouls. Use total rebounds and omit steals, blocks and turnovers because early records lack consistent coverage.
2. Divide by minutes and by team shooting opportunities per player-minute, estimated as (FGA + 0.44 × FTA) / total team player-minutes. This approximates tempo without full possession data. Weight team rates by minutes for traded players.
3. Multiply by 15 and divide by the season’s minutes-weighted mean rate before applying filters. Seasons without usable minutes or tempo remain unrated. Coverage starts in 1951–52.

## TallData Efficiency Score

The legacy All-Star classifier and similarity features still use this earlier score. TPVI is calculated separately.

The score is season-normalized so players are compared against their own league environment instead of only raw totals. It blends:

- Points per game
- Assists per game
- Rebounds per game
- Minutes per game
- True shooting percentage
- Team production share across points, assists, and shot attempts
- Turnovers per game as a penalty
- Field goal attempts per game as a shot-volume penalty

The Shiny app compares this score against All-Star selections and Hall of Fame outcomes to see where the numbers agree with history and where they challenge it.

## Key Questions

This project is designed to answer questions such as:

- Which player seasons looked valuable before the league officially recognized them?
- Can TallData Efficiency Score identify historically meaningful seasons from box score data?
- Which production signals best separate All-Star seasons from the rest of the league?
- Which non-All-Stars had the strongest statistical cases?
- How does era-normalized value compare with Hall of Fame outcomes?

## Current Analysis

The main exploratory script, `scripts/NBA_Pull.R`, loads historical tables, joins player and team season data, and focuses on a sample 2008 player dataset. Current analysis includes:

- Player/team joins using historical IDs
- All-Star flag enrichment
- Per-game statistics such as points, assists, turnovers, rebounds, and minutes
- Team-share statistics such as percentage of team points, field goal attempts, assists, and turnovers
- Efficiency experiments including assist-to-turnover ratio, points per field goal attempt, and points per 48 minutes
- Exploratory visualizations with `ggplot2`
- Correlation, covariance, pair plots, and principal component analysis
- Early classification experiments for All-Star prediction

`scripts/NBA_DB.R` shows an early path for loading the data into a local MySQL database. Early scratch work now lives in `notebooks/` so the project root stays focused.

## How To Run Locally

The project runtime is based on R 4.5.2. You can run it with a local R installation or use Docker for the most repeatable setup.

1. Clone the repository.

   ```bash
   git clone https://github.com/TallData/NBA-Stats.git
   cd NBA-Stats
   ```

2. Open R or RStudio from the project folder.

3. Install the core R packages used by the exploratory scripts.

   ```r
   source("requirements.R")
   ```

4. Run the main analysis script.

   ```r
   source("scripts/NBA_Pull.R")
   ```

5. Launch the Shiny app.

   ```r
   shiny::runApp("app")
   ```

6. Run the All-Star prediction model and export analysis tables.

   ```r
   source("scripts/all_star_model.R")
   ```

7. Export the core shareable charts.

   ```r
   source("scripts/export_visuals.R")
   ```

Note: some scripts reference older package versions, local paths, or a local MySQL setup. The current project is best treated as an exploratory analysis workspace while the data pipeline is modernized.

### Run With Docker

Build the pinned R 4.5.2 runtime:

```bash
docker build --tag nba-legacy-lab .
```

Launch the application:

```bash
docker run --rm --publish 3838:3838 nba-legacy-lab
```

Open `http://localhost:3838` in a browser. The container runs the equivalent of:

```r
shiny::runApp("app", host = "0.0.0.0", port = 3838)
```

The Docker image includes a health check. GitHub Actions also builds the image, starts the app, and confirms the Shiny endpoint responds before a pull request can be considered validated.

### Optional Database Setup

`scripts/NBA_DB.R` can write the loaded tables to a local MySQL database. Set credentials through environment variables instead of editing secrets into the script:

```bash
export DB_NAME="NBA"
export DB_USER="your_mysql_user"
export DB_PASSWORD="your_mysql_password"
export DB_HOST="localhost"
export DB_PORT="3306"
```

## Story Angles To Develop

The current analysis creates the foundation for shareable sports analytics stories like:

- The strongest statistical All-Star snubs by season
- Players whose value appeared in the data before awards or Hall of Fame recognition
- Seasons where team context may have hidden a player's production
- How traditional scoring leaders compare against TallData Efficiency Score
- Era-adjusted comparisons between recognized stars and overlooked contributors

## Screenshots

The app and export scripts produce shareable visual assets for the core story.

## Demo

![NBA Legacy Lab demo](outputs/demo.gif)

### Top 20 Efficiency Seasons

![Top 20 TPVI seasons](outputs/charts/top_20_efficiency_seasons.png)

### Efficiency By Era

![Efficiency by era](outputs/charts/efficiency_by_era.png)

### All-Star Vs Non-All-Star Clusters

![All-Star vs non-All-Star player clusters](outputs/charts/all_star_vs_non_all_star_clusters.png)

### Team Production Share

![Team production share](outputs/charts/team_production_share.png)

### Similar Player Map

![Similar player map](outputs/charts/similar_player_map.png)

Core chart exports now live in `outputs/charts/`:

- `top_20_efficiency_seasons.png`
- `efficiency_by_era.png`
- `all_star_vs_non_all_star_clusters.png`
- `team_production_share.png`
- `similar_player_map.png`

## Shiny App

The main app experience is **NBA Legacy Lab** in `app/app.R`. It lets users:

- Filter historical player seasons by year, conference, games played, and minutes per game
- Rank player seasons by simple efficiency, scoring, true shooting, assist-to-turnover ratio, and team point share
- Rank and compare seasons using TPVI
- Compare TPVI against All-Star and Hall of Fame outcomes
- Explore five shareable visual stories: top efficiency seasons, efficiency by era, player clusters, team production share, and similar player map
- Review All-Star predictor results, confusion matrices, and top prediction misses
- Find high-probability non-selections in the "Who should have been an All-Star?" view
- Highlight one player across the league view
- Review a selected player's career value trend

Product positioning:

- **Explore legacy:** browse historical player seasons through era-adjusted value metrics
- **Compare eras:** see how player profiles shift across decades
- **Predict recognition:** model All-Star-level production and surface overlooked seasons

## Predictive Modeling

`scripts/all_star_model.R` trains a reproducible All-Star prediction workflow using a 70/30 train/test split.

Current model outputs include:

- Logistic regression predictions
- Optional random forest predictions when the `randomForest` package is installed
- Confusion matrix exports
- Top prediction misses
- A ranked `should_have_been_all_stars.csv` table for high-probability non-selections

Generated model outputs are written to `outputs/`.

## GitHub Project Polish

- License: MIT
- Suggested topics: `r`, `nba`, `sports-analytics`, `shiny`, `data-visualization`
- Issue templates: `.github/ISSUE_TEMPLATE/`
- Starter roadmap issues: `.github/ROADMAP_ISSUES.md`

## Roadmap

**First research priority — [TallData Defensive Index](outputs/defense/README.md).** Validate eight defensive measures on independent lineup data before replacing any TPVI component. The four-season beta runs independently and is also available in the dashboard. Classic rankings exclude TDI.

The first release should let a reader pick a season, compare a player with that year's All-Stars, and trace the result to a verified roster and score calculation.

1. **Validate the historical rankings** (#13, #14). Separate leagues, combine team stints before computing rates, and verify player IDs and season conventions against rosters. Of 18,295 NBA player-seasons with games played, 1,827 have multiple rows. Require one row per player and season. Mark missing or inapplicable honors as unknown and exclude them from rankings of non-selections. Test the 2010 Miami LeBron James case and the canceled 1998–99 game.
2. **Unify the data pipeline** (#11, #1, #4, #12). Review [PR #16](https://github.com/TallData/NBA-Stats/pull/16) against those checks and reconcile the dictionary in [PR #9](https://github.com/TallData/NBA-Stats/pull/9). Document season coverage, missing stats and score weights. Require the app and exports to produce identical scores from one shared dataset.
3. **Evaluate the model** (#5). Train on earlier seasons and hold out later ones. Compare precision at roster size and Brier score against simple scoring and base-rate benchmarks respectively. Publish results by era and regenerate exports. Reserve forecasting claims for a model using only information available before selection.
4. **Release the historical explorer** (#6, #8, #3, #7). Verify the comparison table in PR #9, test filters and empty results in CI, then deploy. Confirm a visitor can reproduce a documented comparison from the live link before recording the demo and updating screenshots.

## Repository Structure

```text
.
├── .github/
│   ├── ISSUE_TEMPLATE/
│   └── ROADMAP_ISSUES.md
├── LICENSE
├── R/seasons.R
├── tests/seasons.R
├── app/
│   └── app.R
├── data/
│   ├── Stats_Extended_Before_2013/
│   └── Stats_Extended_2013_Beyond/
├── notebooks/
│   ├── graphic test.R
│   └── sandbox.R
├── outputs/
│   ├── demo.gif
│   ├── charts/
│   │   ├── all_star_vs_non_all_star_clusters.png
│   │   ├── efficiency_by_era.png
│   │   ├── similar_player_map.png
│   │   ├── team_production_share.png
│   │   └── top_20_efficiency_seasons.png
│   ├── logistic_confusion_matrix.csv
│   ├── should_have_been_all_stars.csv
│   └── top_prediction_misses.csv
├── scripts/
│   ├── all_star_model.R
│   ├── export_visuals.R
│   ├── NBA_DB.R
│   └── NBA_Pull.R
├── requirements.R
└── README.md
```

## Status

This is now an early-stage sports analytics product with a clear hook: NBA Legacy Lab helps users explore which players' value may have appeared in the data before it appeared in the official record.

### 2025–26 coverage audit

The pinned archive contains 661 NBA team stints for 582 players. All 13 imported counting fields match. All 30 teams played 82 games (1,230 games), scoring 284,395 points. Player points, assists and field goal attempts reconcile by team. The [ESPN standings](https://site.api.espn.com/apis/v2/sports/basketball/nba/standings?season=2026) differ by one point in Cleveland and Utah points for and Denver and LA Lakers points against. Summing ESPN completed regular-season schedules for those four teams agrees with the archive. Exclude the postponed Denver–Memphis entry. The 406 qualifying IDs and scores match the live export. Of the other 176 players, 130 appeared in fewer than 20 games. This audit covers regular-season Classic only.

### Career similarity research plan

Extend the exploratory PCA map into an age-matched search. Start with a baseline using age and position, then compare standardized Classic profiles and their trajectories over the last three seasons. Exclude future information and self matches. Test whether height, weight and measured wingspan improve results over basketball-only profiles. Historical master records include height and weight. Modern season records provide age and experience in the upstream archive. Audit measurements, dates, units and missingness before use. Keep a performance-only option for players without measurements and disclose coverage. Never fill missing wingspan with zero. Evaluate match stability and next-season errors on later unseen cohorts by position and era before offering forecasts.

## TallData publishing

The [home page](https://talldata.github.io/NBA-Stats/) links to [NBA Legacy Lab](https://talldata.github.io/NBA-Stats/nba.html) and preserves older hash links. To test, build into an empty directory with scripts/build_pages.py and serve over HTTP. Run tests/publication.py and tests/pages_layout.py with that base URL and Python Playwright plus Chromium.

The 2026–27 workflow checks the previous Eastern game date at 09:23 UTC (4:23 a.m. EST or 5:23 a.m. EDT), with a recovery run two hours later. GitHub can delay scheduled jobs. The engine waits for the slate to close and publishes rankings and notes together. Each note uses that night's standings. Regular-season games count toward provisional Classic after 20 appearances and 10 minutes per game. ESPN minutes are rounded. The Cup championship and playoffs do not count toward regular-season ratings. The historical comparator uses the 2025–26 export.

Run `python3 tests/current.py` and `python3 tests/game_feed.py` before release. Keep slates.json, current.json and games.json together on gh-pages. Build into an existing checkout to preserve nightly data. To reconstruct standings in a scratch site with games.json, run `python3 scripts/backfill.py SITE YYYY-MM-DD` through the most recent completed date and verify team counts against ESPN. Use workflow_dispatch to retry a delayed batch.

For new games with published reporting, the workflow runs Qwen2.5 1.5B Instruct locally on the GitHub runner with llama.cpp. Model and runtime downloads are checksum pinned. The model chooses a reporting angle and statistical takeaway from constrained options. The program supplies the language and all calculations. The launch edition contains four separately composed AI notes. No paid inference key is needed. It can add an NBA CBS Sports RSS excerpt if both teams appear within 24 hours after tipoff. Model notes are labeled, rendered as text and linked to sources. Automated filters do not guarantee accuracy. When unavailable, computed notes stand alone. The rolling 60-game file lives on gh-pages. The production client reads that branch directly with a local fallback because bot pushes may skip Pages rebuilds. Preserve the current gh-pages games.json on manual deployments. Never put a token in the web directory.

### Overnight quality checks

Each run reopens the last seven Eastern calendar dates to catch revised box scores. A shooting mismatch without a reviewed resolution stops publication. Inspect the game ID and compare player and team lines with NBA.com before accepting an exception in scripts/reconcile.py. Use a scratch copy of the three live JSON files for testing. Run the current, game_feed, reconciliation and freshness tests, then run `python3 scripts/current.py SITE` and `python3 scripts/freshness.py SITE` in that order. Verify the changes before publishing the files together.

The dashboard shows the last successful batch check in Eastern time, separately from the most recent playing date. At 8 a.m. ET it warns if yesterday has yet to be checked. An independent Actions job audits the public files at 13:17 UTC and fails on stale or inconsistent data. GitHub Actions notification settings control failure delivery. Scheduled jobs can start late. An off day advances the checked date without adding games.
