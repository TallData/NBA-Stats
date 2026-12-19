# TPVI 2.0 candidate comparison

[Position, era and defense evaluation](AUDIT.md)

The 50/50 hybrid is the lead candidate. Matched dispersion is the challenger. These are research results through 2025–26. The dashboard still uses the original TPVI.

[Career totals](career_total.csv) · [Career averages](career_average.csv) · [Peak seasons](peak.csv) · [Five-year primes](prime.csv) · [All qualifying seasons](all_seasons.csv)

## Rules

Run `Rscript scripts/compare_tpvi.R` at the repository root. For each season, P is the percentile of points per tempo-adjusted minute and Z is the sample standard score of that same rate among qualifiers. Both versions replace only the 15% scoring component.

- Hybrid uses H = (P + 50 + 20Z) / 2. The 20-point scale is provisional.
- Matched uses 50 + SD(P) × (H − mean(H)) / SD(H) within each season. This preserves the original scoring spread and gives more credit to extreme rates.
- No clipping or player quotas. Component scores can exceed 100. The composite stayed within 0–100 in this sample.
- A rated season requires 20 games, 10 minutes per game and valid shooting and tempo data. Career totals sum all rated seasons. Averages weight seasons equally and require five. Peak allows one season per player. Prime is the highest mean over five consecutive rated NBA seasons. Each version independently selects the best year or window, preferring the earliest tie.
- CSV years are season start years. Positive gain means the player ranks higher under matched dispersion. Ranks use full precision. In-progress careers can change. The all-seasons table includes repeat players and within-season league ranks.

## Decision evidence

[Benchmark results](../hybrid_study.csv) from [the sensitivity study](../../scripts/hybrid_study.R) use alpha 0.5 and scale 20 for the two candidates. Use the NBA archive and RAPTOR CSV described in the [project README](../../README.md) as the two script arguments.

The hybrid led on mean within-year Spearman correlations with regular-season WAR (.8208 vs .8147), BPM (.8069 vs .8039) and Win Shares (.8794 vs .8711). It ranked 53 of 70 MVPs in the top five versus 52. Matched dispersion had a larger median first-to-tenth gap (12.68 vs 12.08) and one more top-ten BPM match (96 vs 95 across 14 seasons). These are small retrospective differences using partly shared inputs. Keep both candidates pending independent evaluation.

## Top 20 by hybrid rank

The tables show matched ranks for the same players. Tim Duncan enters the matched prime top 20 at #20, replacing Domantas Sabonis. Sort the complete CSVs by matched_rank for the full alternate order.

### Career total

| Rank | Player | Hybrid | Matched rank | Matched | Seasons or period (hybrid / matched) |
|---:|---|---:|---:|---:|---|
| 1 | LeBron James | 1922.48 | 1 | 1955.89 | 23 |
| 2 | Kareem Abdul-Jabbar | 1611.46 | 2 | 1635.74 | 20 |
| 3 | Karl Malone | 1575.35 | 3 | 1601.56 | 19 |
| 4 | Dirk Nowitzki | 1550.84 | 4 | 1574.75 | 21 |
| 5 | Kevin Garnett | 1516.89 | 5 | 1532.09 | 21 |
| 6 | Chris Paul | 1472.24 | 8 | 1484.63 | 20 |
| 7 | Kevin Durant | 1462.44 | 6 | 1489.14 | 18 |
| 8 | Shaquille O'Neal | 1460.16 | 7 | 1486.80 | 19 |
| 9 | Tim Duncan | 1454.16 | 9 | 1474.56 | 19 |
| 10 | Kobe Bryant | 1409.34 | 10 | 1436.16 | 19 |
| 11 | John Stockton | 1381.88 | 11 | 1385.23 | 19 |
| 12 | Vince Carter | 1365.47 | 12 | 1381.75 | 22 |
| 13 | Paul Pierce | 1356.80 | 13 | 1375.63 | 19 |
| 14 | James Harden | 1355.21 | 14 | 1375.62 | 17 |
| 15 | Ray Allen | 1316.45 | 15 | 1333.43 | 18 |
| 16 | Pau Gasol Saez | 1309.03 | 16 | 1321.99 | 18 |
| 17 | Reggie Miller | 1302.40 | 17 | 1318.83 | 18 |
| 18 | Charles Barkley | 1277.62 | 18 | 1294.54 | 16 |
| 19 | Stephen Curry | 1267.40 | 19 | 1289.55 | 16 |
| 20 | Hakeem Olajuwon | 1266.85 | 20 | 1285.51 | 18 |

### Career average

| Rank | Player | Hybrid | Matched rank | Matched | Seasons or period (hybrid / matched) |
|---:|---|---:|---:|---:|---|
| 1 | Nikola Jokić | 87.27 | 1 | 88.44 | 11 |
| 2 | Wilt Chamberlain | 85.24 | 2 | 86.11 | 13 |
| 3 | LeBron James | 83.59 | 3 | 85.04 | 23 |
| 4 | Karl Malone | 82.91 | 4 | 84.29 | 19 |
| 5 | Michael Jordan | 82.42 | 5 | 84.08 | 13 |
| 6 | Luka Dončić | 81.57 | 6 | 83.14 | 8 |
| 7 | Bob Pettit | 81.47 | 7 | 82.89 | 11 |
| 8 | Giannis Antetokounmpo | 81.45 | 9 | 82.73 | 13 |
| 9 | Kevin Durant | 81.25 | 8 | 82.73 | 18 |
| 10 | Larry Bird | 80.91 | 10 | 81.99 | 12 |
| 11 | Kareem Abdul-Jabbar | 80.57 | 11 | 81.79 | 20 |
| 12 | Charles Barkley | 79.85 | 13 | 80.91 | 16 |
| 13 | James Harden | 79.72 | 12 | 80.92 | 17 |
| 14 | Earvin Johnson | 79.59 | 16 | 80.27 | 13 |
| 15 | Karl-Anthony Towns | 79.51 | 14 | 80.68 | 11 |
| 16 | Stephen Curry | 79.21 | 15 | 80.60 | 16 |
| 17 | David Robinson | 78.32 | 17 | 79.44 | 13 |
| 18 | Oscar Robertson | 77.94 | 19 | 78.88 | 14 |
| 19 | Joel Embiid | 77.32 | 18 | 78.99 | 9 |
| 20 | Damian Lillard | 77.27 | 20 | 78.55 | 13 |

### Best season

| Rank | Player | Hybrid | Matched rank | Matched | Seasons or period (hybrid / matched) |
|---:|---|---:|---:|---:|---|
| 1 | Wilt Chamberlain | 93.84 | 1 | 94.82 | 1966–67 / 1963–64 |
| 2 | Nikola Jokić | 93.33 | 2 | 94.72 | 2020–21 |
| 3 | Kareem Abdul-Jabbar | 92.87 | 3 | 94.42 | 1975–76 / 1971–72 |
| 4 | Karl Malone | 91.79 | 4 | 93.56 | 1996–97 |
| 5 | LeBron James | 91.68 | 6 | 93.15 | 2017–18 |
| 6 | Michael Jordan | 91.67 | 5 | 93.39 | 1988–89 |
| 7 | Bob Pettit | 91.07 | 7 | 92.77 | 1958–59 |
| 8 | Kevin Garnett | 90.93 | 8 | 92.33 | 2003–04 |
| 9 | Kevin Durant | 90.43 | 9 | 92.25 | 2013–14 |
| 10 | David Robinson | 89.91 | 10 | 91.62 | 1993–94 |
| 11 | James Harden | 89.82 | 11 | 91.36 | 2016–17 |
| 12 | Giannis Antetokounmpo | 89.77 | 12 | 91.35 | 2023–24 |
| 13 | Tim Duncan | 89.66 | 13 | 91.10 | 2001–02 |
| 14 | Stephen Curry | 88.88 | 14 | 90.74 | 2015–16 |
| 15 | Shaquille O'Neal | 88.66 | 15 | 90.27 | 1999–00 |
| 16 | Larry Bird | 88.40 | 16 | 89.68 | 1985–86 |
| 17 | Domantas Sabonis | 88.16 | 20 | 88.78 | 2023–24 |
| 18 | Kevin Love | 88.07 | 17 | 89.48 | 2013–14 |
| 19 | Oscar Robertson | 87.86 | 19 | 89.01 | 1962–63 / 1961–62 |
| 20 | Luka Dončić | 87.53 | 18 | 89.17 | 2023–24 |

### Five-year prime

| Rank | Player | Hybrid | Matched rank | Matched | Seasons or period (hybrid / matched) |
|---:|---|---:|---:|---:|---|
| 1 | Nikola Jokić | 92.13 | 1 | 93.56 | 2020–21 to 2024–25 |
| 2 | Wilt Chamberlain | 89.82 | 4 | 90.92 | 1963–64 to 1967–68 |
| 3 | LeBron James | 89.68 | 2 | 91.33 | 2008–09 to 2012–13 |
| 4 | Karl Malone | 89.51 | 3 | 91.16 | 1995–96 to 1999–00 |
| 5 | Kareem Abdul-Jabbar | 89.04 | 5 | 90.54 | 1969–70 to 1973–74 |
| 6 | Michael Jordan | 88.44 | 6 | 90.18 | 1987–88 to 1991–92 |
| 7 | Kevin Garnett | 88.13 | 8 | 89.32 | 2001–02 to 2005–06 |
| 8 | James Harden | 87.79 | 7 | 89.48 | 2014–15 to 2018–19 |
| 9 | Giannis Antetokounmpo | 87.08 | 9 | 88.73 | 2017–18 to 2021–22 |
| 10 | Larry Bird | 86.26 | 11 | 87.59 | 1983–84 to 1987–88 |
| 11 | Kevin Durant | 86.21 | 10 | 87.86 | 2009–10 to 2013–14 |
| 12 | Oscar Robertson | 85.77 | 13 | 87.05 | 1961–62 to 1965–66 |
| 13 | Shaquille O'Neal | 85.46 | 12 | 87.13 | 1998–99 to 2002–03 |
| 14 | David Robinson | 84.96 | 14 | 86.39 | 1991–92 to 1995–96 |
| 15 | Charles Barkley | 84.54 | 16 | 85.83 | 1988–89 to 1992–93 |
| 16 | Stephen Curry | 84.49 | 15 | 86.06 | 2013–14 to 2017–18 |
| 17 | Domantas Sabonis | 84.13 | 21 | 84.79 | 2020–21 to 2024–25 |
| 18 | Bob Pettit | 84.02 | 17 | 85.41 | 1958–59 to 1962–63 |
| 19 | Dirk Nowitzki | 83.83 | 19 | 85.27 | 2002–03 to 2006–07 / 2004–05 to 2008–09 |
| 20 | Luka Dončić | 83.73 | 18 | 85.35 | 2019–20 to 2023–24 |
