# TPVI 2.0 decision report

**Recommend Candidate A for all-time comparisons.** Publish A+ separately for the era with recorded defensive events. A+ captures additional information but blending it into only some seasons changes the scale. No live rating changed.

## Rankings

| List | Rows | Shared top 20 | Shared top 100 | A leader | A+ leader with historical fallback |
|---|---:|---:|---:|---|---|
| [A seasons](fallback_top100_A.csv) / [A+ seasons](fallback_top100_plus.csv) | 19,057 | 13 | 84 | Chamberlain 1966–67 · 93.84 | Chamberlain 1966–67 · 93.84 |
| [Career sum](total.csv) | 3,252 | 18 | 93 | James · 1,922.48 | James · 1,889.92 |
| [Career mean](average.csv) | 1,676 | 19 | 88 | Jokić · 87.27 | Chamberlain · 85.24 |
| [Five-year prime](prime.csv) | 1,545 | 16 | 86 | Jokić 2020–21 to 2024–25 · 92.13 | Chamberlain 1963–64 to 1967–68 · 89.82 |

[All scenarios](comparison.csv) · [Coverage and spread](coverage.csv). Each career CSV includes both ranks. Positive gain favors A+. Years are start years. Eligibility requires 20 games, 10 minutes per game and valid inputs. Means require five rated seasons. Each method independently picks the highest mean of five consecutive qualifying seasons, breaking ties by earlier start. Season lists allow repeat players.

## Fairness across eras

A uses the 50/50 scoring hybrid. A+ retains 90% of A and gives 5% each to same-season, same-position steals and blocks per minute percentiles. The five position groups use league percentiles when position is missing or the group has fewer than five observations. We held the prior audit cutoff fixed for the primary comparison.

- **Fallback.** Leave A unchanged before 1977–78. No missing events are scored as zero. Across the 16,005 later seasons, the standard deviation falls from 15.24 to 14.04. That compresses elite scores. Earlier entries in the top 100 rise from 20 to 26. Jokić's 2020–21 moves from second to 26th.
- **[Start in 1973–74](from1973_top100_plus.csv).** Including 795 more seasons with recorded events leaves the problem intact. The 2,257 truly earlier seasons claim 21 top-100 spots versus 16 under A.
- **[Align the distributions](aligned_top100_plus.csv).** Restore each covered season's A mean and standard deviation after adding defense. Pre-1977 entries fall to 15, Jordan leads individual seasons, Jokić leads average and James leads prime. The correction reverses the tilt and does not recover missing information.
- **[Compare A](covered_top100_A.csv) and [A+](covered_top100_plus.csv) from 1977–78 only.** Jokić 2020–21 leads A and Jordan 1988–89 leads A+. James leads career totals and Jokić leads average in both. Jordan leads A+ prime. Careers spanning the cutoff are truncated in this sensitivity check.

## Defensive specialists and two-way play

[Season-level results](honors.csv) · [Group results](cohorts.csv). We used matched All-Defensive selections through 2024–25 as a proxy. The specialist group excludes same-season All-NBA honorees. This describes recognition, not a complete classification of player ability.

| Group | Matched seasons | Improved league rank | A top tenth | A+ top tenth | Mean percentile gain |
|---|---:|---:|---:|---:|---:|
| All-Defense only | 284 | 221 | 54 | 82 | 3.25 |
| Both teams | 200 | 110 | 170 | 177 | 0.78 |

Prime ranks illustrate variation. Ben Wallace moved 895→708, Draymond Green 351→209 and Kawhi Leonard 134→73. Dikembe Mutombo moved 327→328. Blocks and steals alone cannot measure deterrence, switching, positioning or communication.

## Independent defensive check

We isolated [FiveThirtyEight's regular-season on/off component](https://github.com/fivethirtyeight/data/tree/master/nba-raptor) from its box-score and blended measures. Traded players use possession-weighted team estimates. This is an external lineup-based comparison, not causal ground truth. It is sensitive to teammates, opponents and playing time. The source belongs to the RAPTOR family already used for development.

| [Same-year sample](onoff.csv) | Rows | Defense A | Defense A+ | Overall A | Overall A+ |
|---|---:|---:|---:|---:|---:|
| All matches | 3,456 | −.001 | .039 | .410 | .432 |
| ≥2,000 possessions | 2,483 | .008 | .059 | .404 | .431 |
| ≥4,000 possessions | 932 | .115 | .170 | .409 | .436 |
| [Next season](next_year.csv) | 2,751 | −.010 | .020 | .291 | .305 |

These are unweighted means of annual Spearman correlations. Same-year data cover 2013–14 through 2021–22. Next-year comparisons use the first eight rating years and players with subsequent observations. A+ improved defensive agreement in every year on both tests. The event component alone correlated .243 with same-year defensive on/off. Overall ratings have very weak defensive correlations. Repeated players, award voting and selective minutes limit interpretation. No significance or causal claim follows.

## Reproduction

Use the [project inputs](../../../README.md) and the published A season scores. The script also reruns the prior audit.

```sh
curl -fsSL https://raw.githubusercontent.com/fivethirtyeight/data/master/nba-raptor/modern_RAPTOR_by_team.csv -o /tmp/teamsR.csv
Rscript scripts/final_tpvi.R /tmp/nba.zip /tmp/raptor.csv /tmp/teamsR.csv
```

## Top 100 individual seasons side by side

| Rank | A | Score | A+ with historical fallback | Score |
|---:|---|---:|---|---:|
| 1 | Wilt Chamberlain · 1966–67 | 93.84 | Wilt Chamberlain · 1966–67 | 93.84 |
| 2 | Nikola Jokić · 2020–21 | 93.33 | Wilt Chamberlain · 1963–64 | 93.10 |
| 3 | Nikola Jokić · 2023–24 | 93.22 | Kareem Abdul-Jabbar · 1975–76 | 92.87 |
| 4 | Wilt Chamberlain · 1963–64 | 93.10 | Kareem Abdul-Jabbar · 1971–72 | 92.73 |
| 5 | Kareem Abdul-Jabbar · 1975–76 | 92.87 | Michael Jordan · 1988–89 | 91.85 |
| 6 | Nikola Jokić · 2024–25 | 92.83 | Wilt Chamberlain · 1965–66 | 91.27 |
| 7 | Kareem Abdul-Jabbar · 1971–72 | 92.73 | LeBron James · 2008–09 | 91.10 |
| 8 | Nikola Jokić · 2021–22 | 92.08 | Bob Pettit · 1958–59 | 91.07 |
| 9 | Karl Malone · 1996–97 | 91.79 | Kareem Abdul-Jabbar · 1976–77 | 90.48 |
| 10 | LeBron James · 2017–18 | 91.68 | Wilt Chamberlain · 1967–68 | 90.43 |
| 11 | Michael Jordan · 1988–89 | 91.67 | Kevin Garnett · 2003–04 | 90.19 |
| 12 | Wilt Chamberlain · 1965–66 | 91.27 | David Robinson · 1993–94 | 90.15 |
| 13 | LeBron James · 2008–09 | 91.24 | LeBron James · 2017–18 | 90.01 |
| 14 | Bob Pettit · 1958–59 | 91.07 | Kareem Abdul-Jabbar · 1970–71 | 89.85 |
| 15 | LeBron James · 2012–13 | 91.03 | Michael Jordan · 1989–90 | 89.78 |
| 16 | Kevin Garnett · 2003–04 | 90.93 | LeBron James · 2009–10 | 89.47 |
| 17 | Kareem Abdul-Jabbar · 1976–77 | 90.48 | James Harden · 2018–19 | 89.36 |
| 18 | Karl Malone · 1997–98 | 90.45 | Kareem Abdul-Jabbar · 1973–74 | 89.31 |
| 19 | Kevin Durant · 2013–14 | 90.43 | Michael Jordan · 1987–88 | 89.29 |
| 20 | Wilt Chamberlain · 1967–68 | 90.43 | LeBron James · 2012–13 | 89.27 |
| 21 | Nikola Jokić · 2025–26 | 90.18 | Nikola Jokić · 2023–24 | 89.19 |
| 22 | Kevin Garnett · 2002–03 | 90.16 | Kevin Garnett · 2002–03 | 88.95 |
| 23 | Kevin Garnett · 2004–05 | 90.06 | Kevin Garnett · 2004–05 | 88.81 |
| 24 | David Robinson · 1993–94 | 89.91 | Nikola Jokić · 2021–22 | 88.77 |
| 25 | Kareem Abdul-Jabbar · 1970–71 | 89.85 | Nikola Jokić · 2024–25 | 88.75 |
| 26 | James Harden · 2016–17 | 89.82 | Nikola Jokić · 2020–21 | 88.73 |
| 27 | Giannis Antetokounmpo · 2023–24 | 89.77 | Giannis Antetokounmpo · 2018–19 | 88.63 |
| 28 | Tim Duncan · 2001–02 | 89.66 | LeBron James · 2011–12 | 88.52 |
| 29 | Michael Jordan · 1989–90 | 89.54 | Wilt Chamberlain · 1962–63 | 88.33 |
| 30 | Karl Malone · 1999–00 | 89.53 | David Robinson · 1995–96 | 88.32 |
| 31 | LeBron James · 2009–10 | 89.36 | Michael Jordan · 1990–91 | 88.27 |
| 32 | Karl Malone · 1992–93 | 89.34 | James Harden · 2014–15 | 88.26 |
| 33 | Kareem Abdul-Jabbar · 1973–74 | 89.31 | Karl Malone · 1996–97 | 88.20 |
| 34 | Nikola Jokić · 2022–23 | 89.19 | James Harden · 2016–17 | 88.17 |
| 35 | Giannis Antetokounmpo · 2024–25 | 88.96 | Kevin Durant · 2012–13 | 87.89 |
| 36 | Stephen Curry · 2015–16 | 88.88 | Oscar Robertson · 1962–63 | 87.86 |
| 37 | Karl Malone · 1990–91 | 88.86 | Hakeem Olajuwon · 1992–93 | 87.84 |
| 38 | LeBron James · 2013–14 | 88.78 | Oscar Robertson · 1961–62 | 87.81 |
| 39 | James Harden · 2018–19 | 88.77 | Giannis Antetokounmpo · 2016–17 | 87.63 |
| 40 | LeBron James · 2011–12 | 88.76 | James Harden · 2019–20 | 87.62 |
| 41 | Shaquille O'Neal · 1999–00 | 88.66 | Giannis Antetokounmpo · 2023–24 | 87.60 |
| 42 | Karl Malone · 1995–96 | 88.50 | Giannis Antetokounmpo · 2021–22 | 87.52 |
| 43 | Karl Malone · 1989–90 | 88.47 | Larry Bird · 1984–85 | 87.52 |
| 44 | Larry Bird · 1985–86 | 88.40 | Kevin Durant · 2013–14 | 87.50 |
| 45 | Kevin Durant · 2012–13 | 88.40 | Kareem Abdul-Jabbar · 1972–73 | 87.49 |
| 46 | Giannis Antetokounmpo · 2021–22 | 88.33 | Larry Bird · 1985–86 | 87.49 |
| 47 | Wilt Chamberlain · 1962–63 | 88.33 | Oscar Robertson · 1963–64 | 87.45 |
| 48 | Michael Jordan · 1987–88 | 88.32 | Karl Malone · 1997–98 | 87.45 |
| 49 | Karl Malone · 1994–95 | 88.29 | James Harden · 2015–16 | 87.42 |
| 50 | Kareem Abdul-Jabbar · 1979–80 | 88.18 | Karl Malone · 1992–93 | 87.42 |
| 51 | Domantas Sabonis · 2023–24 | 88.16 | Shai Gilgeous-Alexander · 2023–24 | 87.21 |
| 52 | Giannis Antetokounmpo · 2018–19 | 88.14 | David Robinson · 1994–95 | 87.06 |
| 53 | Kevin Love · 2013–14 | 88.07 | Elgin Baylor · 1962–63 | 86.88 |
| 54 | James Harden · 2014–15 | 88.05 | Stephen Curry · 2015–16 | 86.87 |
| 55 | Larry Bird · 1987–88 | 88.01 | Nikola Jokić · 2025–26 | 86.85 |
| 56 | LeBron James · 2010–11 | 88.00 | Kareem Abdul-Jabbar · 1979–80 | 86.80 |
| 57 | Oscar Robertson · 1962–63 | 87.86 | Shai Gilgeous-Alexander · 2024–25 | 86.76 |
| 58 | Oscar Robertson · 1961–62 | 87.81 | Kevin Garnett · 2005–06 | 86.63 |
| 59 | Larry Bird · 1984–85 | 87.77 | Karl Malone · 1994–95 | 86.58 |
| 60 | Kareem Abdul-Jabbar · 1978–79 | 87.72 | Walt Bellamy · 1962–63 | 86.50 |
| 61 | David Robinson · 1995–96 | 87.61 | Karl Malone · 1999–00 | 86.44 |
| 62 | Luka Dončić · 2023–24 | 87.53 | Michael Jordan · 1995–96 | 86.31 |
| 63 | Kareem Abdul-Jabbar · 1972–73 | 87.49 | Giannis Antetokounmpo · 2017–18 | 86.30 |
| 64 | James Harden · 2015–16 | 87.48 | Michael Jordan · 1984–85 | 86.30 |
| 65 | Oscar Robertson · 1963–64 | 87.45 | Bob Lanier · 1973–74 | 86.26 |
| 66 | Michael Jordan · 1990–91 | 87.34 | LeBron James · 2010–11 | 86.21 |
| 67 | Domantas Sabonis · 2022–23 | 87.33 | Kareem Abdul-Jabbar · 1978–79 | 86.18 |
| 68 | James Harden · 2019–20 | 87.32 | Tim Duncan · 2001–02 | 86.13 |
| 69 | Giannis Antetokounmpo · 2016–17 | 87.30 | Karl Malone · 1995–96 | 86.13 |
| 70 | Karl Malone · 1998–99 | 87.28 | Dwyane Wade · 2008–09 | 86.08 |
| 71 | Shaquille O'Neal · 2000–01 | 87.20 | Dolph Schayes · 1956–57 | 86.02 |
| 72 | LeBron James · 2016–17 | 87.18 | Larry Bird · 1987–88 | 85.97 |
| 73 | Kevin Durant · 2011–12 | 87.07 | Kevin Durant · 2011–12 | 85.94 |
| 74 | Tim Duncan · 2002–03 | 86.97 | Michael Jordan · 1991–92 | 85.92 |
| 75 | Elgin Baylor · 1962–63 | 86.88 | Kareem Abdul-Jabbar · 1969–70 | 85.85 |
| 76 | Kevin Garnett · 2005–06 | 86.83 | Giannis Antetokounmpo · 2019–20 | 85.77 |
| 77 | Hakeem Olajuwon · 1992–93 | 86.70 | Giannis Antetokounmpo · 2024–25 | 85.67 |
| 78 | Chris Paul · 2008–09 | 86.70 | Larry Bird · 1986–87 | 85.62 |
| 79 | Joel Embiid · 2021–22 | 86.69 | Giannis Antetokounmpo · 2020–21 | 85.54 |
| 80 | Shai Gilgeous-Alexander · 2024–25 | 86.64 | James Harden · 2017–18 | 85.53 |
| 81 | Giannis Antetokounmpo · 2019–20 | 86.59 | Nikola Jokić · 2022–23 | 85.53 |
| 82 | Walt Bellamy · 1962–63 | 86.50 | Dolph Schayes · 1952–53 | 85.48 |
| 83 | Karl-Anthony Towns · 2016–17 | 86.48 | Hakeem Olajuwon · 1993–94 | 85.45 |
| 84 | Larry Bird · 1986–87 | 86.46 | Luka Dončić · 2023–24 | 85.30 |
| 85 | Michael Jordan · 1995–96 | 86.46 | Karl Malone · 1990–91 | 85.23 |
| 86 | Charles Barkley · 1988–89 | 86.35 | Bob Lanier · 1974–75 | 85.20 |
| 87 | Dirk Nowitzki · 2005–06 | 86.34 | Julius Erving · 1980–81 | 85.15 |
| 88 | Kevin Durant · 2018–19 | 86.27 | Joel Embiid · 2021–22 | 85.14 |
| 89 | Bob Lanier · 1973–74 | 86.26 | Dolph Schayes · 1957–58 | 85.09 |
| 90 | Giannis Antetokounmpo · 2017–18 | 86.25 | Russell Westbrook · 2016–17 | 85.08 |
| 91 | Karl Malone · 2000–01 | 86.17 | Bob Pettit · 1963–64 | 85.05 |
| 92 | Shai Gilgeous-Alexander · 2023–24 | 86.17 | Karl Malone · 1989–90 | 85.05 |
| 93 | LeBron James · 2015–16 | 86.14 | Kobe Bryant · 2002–03 | 84.94 |
| 94 | Giannis Antetokounmpo · 2020–21 | 86.12 | Wilt Chamberlain · 1968–69 | 84.88 |
| 95 | Dolph Schayes · 1956–57 | 86.02 | LeBron James · 2013–14 | 84.84 |
| 96 | David Robinson · 1994–95 | 86.00 | LeBron James · 2015–16 | 84.74 |
| 97 | Charles Barkley · 1992–93 | 85.95 | LeBron James · 2005–06 | 84.72 |
| 98 | Kareem Abdul-Jabbar · 1969–70 | 85.85 | Cliff Hagan · 1959–60 | 84.70 |
| 99 | Shaquille O'Neal · 1993–94 | 85.72 | David Robinson · 1990–91 | 84.67 |
| 100 | Russell Westbrook · 2016–17 | 85.72 | Luka Dončić · 2025–26 | 84.64 |
