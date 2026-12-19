# TPVI 2.1B · Partial adjustment study

[Compare the top 20 for every blend](rankings.md) · [Summary](summary.csv) · [Correlation and overlap](agreement.csv) · [Paired intervals](paired_delta.csv)

**Advance A50R25 for validation. Keep Classic public.** Among the nine blends this option has the smallest range of positional means, closest positional agreement with BPM and strongest Win Shares correlation. Its on/off correlation trails Classic. A25R50 leads on BPM, offensive BPM and VORP, at the cost of a wider range of position means and weaker Win Shares agreement. These are exploratory tradeoffs. No aggregate ranking criterion was set before examining the results.

## Method

Reproduce the [2.1 design](../tpvi21/README.md), including team-stint handling, eligibility, position fallback and peak definitions. The runner asserts identical Classic and 2.1 ranks and peak start years for every player across all three pools. ACRT in CSVs denotes full 2.1. The production pipeline is unchanged.

- A25, A37.5 and A50 put 25%, 37.5% and 50% of the dedicated playmaking signal on 50 + 20 times the seasonal sample z-score of assists per exposure. The balance uses the league percentile. The weight of the dedicated playmaking component stays at 8.5%.
- R25, R50 and R75 put 25%, 50% and 75% of the rebounding signal on the seasonal position percentile. The balance uses the league percentile. Rebounds retain 12.75% where turnover data is used and 17% otherwise.
- Hold the 2.1 creation proxy and adjusted turnover measure fixed, including the original 50/50 hybrid for combined creation. This isolates the two blends relative to 2.1. Comparisons to Classic include all changes.
- Each player's peak is their highest mean over three consecutive eligible seasons, separately selected per model. Coverage includes 19,057 rated seasons (1951–52 to 2025–26) and 2,083 players with windows. [All peaks](history_peaks.csv) and [season scores](seasons.csv) include every blend.

## Interpretation

Matched peak Spearman correlations use 995 players for the four Basketball Reference measures and 215 for the separate RAPTOR on/off comparison. All models share eligible windows within each pool. [Matched top 20](matched_top20.csv) and [on/off top 20](onoff_top20.csv) include benchmark ties. Agreement also reports mean annual correlations. Box-score measures share inputs and are correlated with one another. The less box-score-dependent on/off sample spans only 2013–14 to 2021–22.

Position diagnostics include means, final-season position counts for peak leaders, and average absolute differences between model and benchmark position means in within-year percentile points (five positions equally weighted). Unknown positions are excluded from these comparisons. These are descriptive tests, not a target quota. [Decade splits](history_decades.csv) show that small pooled gaps can hide opposite effects. In the 1990s A50R25 point guards averaged 54.3 versus centers at 42.6 in percentile units. In the partial 2020s centers led 58.1 to 52.2. Position records and role definitions vary over time.

Paired intervals use 1,000 player bootstrap draws per benchmark on fixed peak scores. Positive deltas favor the blend. Against Classic, only offensive BPM clearly improves for A50R25 in these nominal 95% intervals. No multiple-testing adjustment, external holdout or shared-season correction. The comparison cannot establish a definitive winner.

Run the [original preparation](../tpvi21/README.md#reproduce-from-the-repository-root), then:

    python scripts/study21.py /tmp/base21.csv /tmp/nba.zip /tmp/teamsR.csv --blend

## Selection review

[Career top 20s](careers.md) · [All four rankings for every player](career_comparison.csv) · [Season profiles](shot_profiles.csv) · [All validation outcomes](validation.csv)

**Retain Classic.** The two finalists better capture offensive box-score production, but neither demonstrates a durable gain in offensive impact. The new playoff endpoint does not separate the models. The original historical data have already informed model development. Reserve the next complete, unseen regular season for confirmation before any promotion.

### Positional differences

Range across the five positions of their mean within-season percentile ranks, in percentile points, from [all rated player-seasons](era_fairness.csv). Larger values mean more separation. Role distributions change over time. Differences do not establish discrimination. Outer decades are partial.

| Start decade | Classic | 2.1 | A50R25 | A25R50 |
|---|---:|---:|---:|---:|
|1950s|19.9|12.5|18.6|16.6|
|1960s|6.6|11.6|3.2|4.8|
|1970s|9.5|18.5|8.0|12.3|
|1980s|3.7|14.8|4.8|8.9|
|1990s|9.8|21.3|11.8|15.8|
|2000s|8.9|18.7|9.1|13.0|
|2010s|9.4|12.3|8.8|10.3|
|2020s|14.8|9.8|12.7|10.2|

A50R25 narrows the gap versus Classic in five decades and widens it in the 1980s through 2000s. The 1950s have limited position coverage and no turnover component. The file includes role counts and the fraction of each position above the 90th percentile. Unknown positions are excluded from the ranges.

### Creation and impact

Use the original pinned Player Play By Play, Advanced and Player Shooting tables and FiveThirtyEight modern RAPTOR by team. Require 1,500 regular-season minutes in each observed season. Take unweighted means of within-year Spearman correlations. Year is season start. Lag 0 is concurrent. Lag 1 uses the immediately preceding season for prediction. Early outcomes end in 2017–18 and late outcomes start in 2018–19. The time split measures stability retrospectively and does not create fresh historical observations. Next-year comparisons select returning players.

The proxy (points + twice assists) per adjusted minute correlates .997 with recorded points plus actual points generated by assists per adjusted minute in the late period. That is a mechanical accuracy check. It shares inputs. Separate impact measures are offensive RAPTOR on/off, net on/off per 100 and on-court point differential. They depend on lineups, overlap with each other and do not isolate individual causality. Comparing AT with ACT isolates adding creation to hybrid passing plus adjusted security. Late concurrent offensive on/off drops from .475 to .470, and next-year offensive on/off drops from .372 to .366. Neither finalist beats Classic on that next-year measure across four available late seasons.

[Yearly results](validation_annual.csv) · [Playoff test](playoff_test.csv) · [Paired intervals](validation_intervals.csv)

Use regular-season scores to rank a previously unused target, possession-weighted playoff offensive RAPTOR on/off from 2013–14 to 2021–22. Require 200 playoff minutes. This is a separate outcome for the same underlying population. Qualifying teams and deep runs are overrepresented. Across 502 player-seasons Classic scores .227, 2.1 .232, A50R25 .229 and A25R50 .230. All three differences from Classic include zero in nominal 95% intervals. Intervals resample paired years 5,000 times without refitting. They are exploratory, especially with only four late years for offensive RAPTOR. No multiplicity adjustment. Freeze candidates and test the next full season on next-year net on/off and position gaps without retuning. Require repeatable gains before changing weights.

### Scoring burden

Expected effective field goal percentage applies annual attempt-weighted league conversion rates to each player's shot shares at 0–3, 3–10, 10–16, 16 feet to the arc, and three-point range. League rates use the rated population and rounded public splits. Three-point makes count 1.5 times. Unassisted share covers made baskets only. Neither measures contests, shot clock or defensive attention. No pre-tracking imputation. Profiles require 1,500 minutes and shot location data.

Kobe Bryant's 2005–06 usage was 38.7% versus 32.9% in 2002–03. His estimated unassisted share was 56.2% versus 60.0%. His effective shooting exceeded location expectation by 1.63 versus 2.47 percentage points. The higher workload in 2005–06 did not also yield a larger location-adjusted margin. No individualized bonus follows from this comparison.

Career exports cover totals, means (five rated seasons minimum), single-season maxima and the best five consecutive rated seasons. All four Classic rank vectors are checked against the published career export. Reproduce with the same --blend command above.
