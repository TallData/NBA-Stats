# TPVI 2.1 · Three-year peak study

[Side-by-side top 20s and all 16 experiments](rankings.md) · [Agreement](agreement.csv) · [Uncertainty](paired_delta.csv)

**Keep Classic as the default.** The full experiment (ACRT) brings Magic Johnson from 25th to 9th and John Stockton from 81st to 27th. It tracks offensive BPM more closely but sacrifices agreement with Win Shares and shows no reliable gain in modern on/off. These tests describe historical agreement. They do not establish causal impact or predict future performance.

## Design

Reproduce all 19,057 Classic scores within 1e-8. Each player gets their largest arithmetic mean over three consecutive rated NBA regular seasons, equal weight per year, no gaps, no credit for MVPs. Use earliest window on ties and competition ranks after rounding means to 12 decimals. Choose the peak independently for every metric, restricting all to the same eligible windows within each comparison. This measures player ordering, not agreement on peak dates. The roles in peak files refer to the final season. Scores across variants have different spreads.

- **History** covers 1951–52 to 2025–26, 2,083 players with a window. [All peaks](history_peaks.csv) · [Selected players](history_focus.csv) · [All seasons](seasons.csv)
- **Matched** uses 8,891 common seasons from 1973–74, at least 1,500 minutes per season and all four external stats present. 995 players have a window. Box Plus/Minus, offensive BPM, VORP and Win Shares share box-score inputs with Classic. VORP also depends directly on BPM. These are not independent votes. [All peaks](matched_peaks.csv) · [Selected players](matched_focus.csv)
- **On/off** uses the same minutes floor and FiveThirtyEight regular-season RAPTOR on/off total, possession-weighted across team stints. Covers 2013–14 through 2021–22 with 1,601 common seasons and 215 players with windows. This check is less dependent on box scores but sensitive to teammates, role, noise and truncated careers. [All peaks](onoff_peaks.csv)

Use the pinned Basketball Reference via Kaggle archive in the root README. Use aggregate rows for trades. Modern players use source IDs. Earlier years require unique matches on year, games, points, assists and rebounds. Recover missing matches from unambiguous one-to-one ID pairs anchored in another season when that source year exists. 27 player-seasons lack usable position. Matches can still contain historical data errors.

## What changes

Letters identify the active switches. All coefficients below are exploratory choices applied league-wide. Exposure is minutes times team shooting tempo. Hybrid means half seasonal percentile and half (50 + 20 × seasonal sample z-score).

- A replaces the 17% assist percentile with hybrid assists per exposure.
- C replaces half the combined scoring and playmaking block with 16% hybrid (points + 2 × assists) per exposure. This basic creation proxy omits the extra point on assisted threes and does not measure actual on-court team share. It reallocates existing weight but retains correlated inputs.
- R replaces the rebounding percentile with a same-season position percentile (first listed PG, SG, SF, PF or C, league fallback if unknown or fewer than ten peers). Rebounding keeps 12.75% when turnover information exists and 17% otherwise.
- T changes ball security from 1977–78 when observed. Within each season regress turnovers per action on an intercept, actions per exposure and assists per action. Actions = FGA + 0.44 × FTA + assists + turnovers. Rank negative residuals at 4.25% weight. This is a workload proxy with turnovers in the denominator, not measured touches. Earlier seasons keep the existing fallback.
- The fifth change is the three-year window applied to every combination, including unchanged Classic.

## Interpreting the evidence

Agreement reports Spearman correlations of player peaks, overlap of the model top 20 with benchmark ranks up to 20 (including all ties), and the equal-weighted mean within-year Spearman correlation across eligible seasons. Dashes in the comparison tables denote ranks skipped after a tie. Benchmark scores retain their own units. Paired delta gives 95% percentile intervals for full minus Classic peak correlations from 1,000 player bootstrap draws with replacement. Intervals omit shared-era uncertainty, model refitting and multiple-testing adjustment. No untouched validation set was reserved.

The full experiment raises average PG seasons from 50.45 to 54.60 and reduces centers from 50.53 to 46.59. PG representation in the historical top 20 moves from four to eight while centers fall from six to three. Those shifts flag a role tradeoff without establishing the correct distribution. Full position adjustment alone reduces peak Win Shares agreement from 0.871 to 0.811. The assist hybrid alone improves Win Shares but loses ground on BPM. Test partial position adjustments on held-out seasons before choosing weights. Avoid tuning toward selected player ranks.

## Reproduce from the repository root

Use R with dplyr and Python with pandas, NumPy and SciPy. The scripts write research files only.

    Rscript scripts/prepare21.R /tmp/base21.csv
    curl -fL https://raw.githubusercontent.com/fivethirtyeight/data/master/nba-raptor/modern_RAPTOR_by_team.csv -o /tmp/teamsR.csv
    python scripts/study21.py /tmp/base21.csv /tmp/nba.zip /tmp/teamsR.csv
