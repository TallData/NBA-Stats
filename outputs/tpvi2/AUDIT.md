# TPVI 2.0 evaluation

**Keep A (50/50 scoring hybrid) in the lead and B (matched dispersion) in comparison.** Neither version resolves position and era differences. Test a separate defensive variant for seasons with adequate coverage. No dashboard rating has changed.

## 1. Who reaches the top tenth of a season?

Each percentage is the fraction of that role's qualifying seasons reaching the top floor(N/10) places in the same NBA season. The denominator changes with league size. Point guards are the guard group. Wings combine SG and SF. Power forwards remain separate to avoid counting them as centers. The [five-position results](positions.csv) retain shooting guards separately.

| Starting decade | A · PG | A · wings | A · PF | A · centers |
|---|---:|---:|---:|---:|
| 1950s | 3.6% | 5.6% | 13.3% | 22.0% |
| 1960s | 10.1% | 7.3% | 9.5% | 14.6% |
| 1970s | 8.6% | 8.0% | 6.6% | 18.0% |
| 1980s | 7.6% | 10.6% | 9.3% | 11.0% |
| 1990s | 9.8% | 10.2% | 9.8% | 9.2% |
| 2000s | 10.2% | 10.5% | 11.8% | 6.6% |
| 2010s | 12.0% | 7.8% | 10.0% | 11.6% |
| 2020s | 12.4% | 6.4% | 12.4% | 12.6% |

Across all years A has a center–wing gap of 2.8 percentage points versus 2.4 for B. Shooting guards reach 7.8% under A versus 9.7% for small forwards. The pattern reverses for centers in the 2000s. Interpret that decade cautiously because 192 records lack positions. The modern average TPVI percentile for wings is actually 0.94 points *above* their BPM percentile. A lower frequency at the top alone cannot establish systematic undervaluation.

[Both versions by decade](roles_by_decade.csv) · [Modern roles](modern_roles.csv)

## 2. Are decades overrepresented?

Expected counts are proportional to the 19,057 qualifying player-seasons. Each player's repeated seasons count separately. The 1950s begin in 1951–52 and the 2020s end in 2025–26.

| Decade | Expected in 100 | A | B |
|---|---:|---:|---:|
| 1950s | 3.9 | 2 | 1 |
| 1960s | 5.4 | 11 | 10 |
| 1970s | 10.5 | 9 | 9 |
| 1980s | 13.5 | 9 | 9 |
| 1990s | 16.4 | 17 | 16 |
| 2000s | 18.0 | 12 | 12 |
| 2010s | 19.7 | 24 | 24 |
| 2020s | 12.7 | 16 | 19 |

The 1960s have the largest proportional excess. Under A they still contribute eight of the best 100 unique player peaks versus 5.2 expected from their share of all player peaks. The 2020s result reverses to 11 versus 16.4 expected with one peak per player. The cutoff, incomplete careers, league expansion and missing early turnover data limit interpretation. Avoid decade quotas.

[Top 20, 100, 500 and best-season sensitivity](eras.csv)

## 3. Does defense add information?

For 1977–78 onward, replace 5%, 10% or 15% of the composite with an equal blend of steals and blocks per minute percentiles. Compare ranking those rates league-wide with ranking within the five season-specific positions. Unknown positions and groups below five keep league percentiles. Annual correlations are Spearman correlations across available pairs, averaged equally across years.

| Candidate | Defensive weight | Defensive RAPTOR | WAR | DBPM | BPM | Win Shares | All-Defense in top tenth |
|---|---|---:|---:|---:|---:|---:|---:|
| A | None | .209 | .804 | .145 | .807 | .879 | 224/484 |
| A | 10% league | .282 | .826 | .236 | .839 | .887 | 249/484 |
| A | 5% by position | .250 | .821 | .191 | .826 | .884 | 242/484 |
| A | 10% by position | .294 | .834 | .241 | .840 | .883 | 259/484 |
| A | 15% by position | .339 | .842 | .294 | .850 | .874 | 274/484 |
| B | None | .198 | .798 | .129 | .804 | .871 | 218/484 |
| B | 10% by position | .280 | .828 | .223 | .838 | .876 | 251/484 |

The 10% position trial improved A's defensive RAPTOR correlation in 45 of 45 available seasons and DBPM in 14 of 14. Win Shares improved in 12 of 14 but dropped below baseline on average at 15%. Modern center and wing top-decile rates were 12.2% and 7.3% at baseline, 14.2% and 6.7% with 10% league weighting, and 12.5% and 7.4% with 10% by position. Position adjustment largely avoided the additional gap but left the existing gap intact.

**Next check:** validate 10% by position against held-out lineup or tracking measures of defensive impact before adoption. The external box-score metrics also use steals and blocks. Awards reflect voting, and repeated players across seasons preclude treating results as independent trials. Neither event captures deterrence or off-ball positioning. Keep the cross-era score consistent until an early-era comparison is defensible.

[League tests](defense.csv) · [Annual results](defense_annual.csv) · [Position tests](relative_defense.csv) · [Annual results](relative_annual.csv) · [Position sensitivity](relative_roles.csv)

## Reproduction

Run `Rscript scripts/compare_tpvi.R` then `Rscript scripts/audit_tpvi.R /tmp/nba.zip /tmp/raptor.csv` using the [repository sources](../../README.md). The audit uses the season position from Player Totals. Pre-2012 matches require unique year, games, points, rebounds and assists on both sides. Modern rows use source IDs. 250 rows have unknown position and stay in the league denominator. Defensive RAPTOR and WAR cover 1977–78 through 2021–22 in this test. Advanced metrics cover 2012–13 through 2025–26. All-Defense counts include matched eligible selections through 2024–25 only.
