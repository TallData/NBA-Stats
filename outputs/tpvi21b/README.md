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
