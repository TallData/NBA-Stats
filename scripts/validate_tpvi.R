library(dplyr)
source("R/seasons.R")
dir <- "data/Stats_Extended_Before_2013"
s <- filter(build_seasons(dir), year < 2012, is.finite(tpvi))
components <- names(tpvi_weights)
s <- mutate(s,
  initial = as.vector(as.matrix(s[components]) %*% initial_weights),
  no_role = (tpvi - .17 * responsibility) / .83,
  old_role = tpvi - .17 * responsibility) %>%
  group_by(year) %>%
  mutate(share = percentile(team_production_share),
         old_role = old_role + .17 * share) %>% ungroup()
print(round(cor(s[c(components, "share")], use = "complete.obs"), 2))
print(s %>% group_by(pos = substr(position, 1, 1)) %>%
  summarise(n = n(), mean_tpvi = mean(tpvi), top_decile = mean(tpvi >= quantile(s$tpvi,.9)),
            no_role_mean = mean(no_role)))
print(s %>% slice_max(tpvi, n = 20) %>% count(player_name))
awards <- read.csv(file.path(dir, "basketball_awards_players.csv")) %>%
  filter(lgID == "NBA", award == "Most Valuable Player") %>% distinct(year, playerID)
cat("MVP records", nrow(awards), "matched", nrow(semi_join(s, awards, by=c("year","playerID"))), "\n")
# Only one-to-one exact name matches in the same season. NBA years are start years.
unique_names <- function(x) x %>% add_count(year, player_name) %>% filter(n == 1) %>% select(-n)
impact <- read.csv(commandArgs(TRUE)[1]) %>%
  mutate(year = season - 1) %>% unique_names()
matched <- inner_join(unique_names(s), impact, by = c("year","player_name"))
cat("External matches", nrow(matched), "of", sum(s$year %in% impact$year), range(matched$year), "\n")
for (metric in c("tpvi","per_rating","no_role","old_role","initial")) {
  ranked <- s %>% group_by(year) %>% mutate(place = min_rank(-.data[[metric]])) %>% ungroup()
  mvp <- semi_join(ranked, awards, by=c("year","playerID"))
  games <- filter(ranked, all_star != "Unknown", place <= 24)
  cat(metric, "MVP top five", sum(mvp$place <= 5), "appearance precision@24", mean(games$all_star=="All-Star"), "\n")
  print(matched %>% group_by(period = if_else(year >= 2000, "2000+", "before 2000")) %>%
    summarise(n=n(), across(c(war_reg_season, raptor_total, raptor_defense),
      ~cor(.data[[metric]], .x, method="spearman", use="complete.obs"))))
}

# Diagnostic only. Do not backfill missing early defensive stats as zeros.
defense <- s %>% filter(year >= 1977) %>% group_by(year) %>%
  mutate(events = (percentile(steals / minutes) + percentile(blocks / minutes)) / 2,
         trial = .90 * tpvi + .10 * events) %>% ungroup() %>%
  select(year, playerID, trial)
sample_def <- inner_join(matched, defense, by = c("year", "playerID"))
for (metric in c("tpvi","trial")) {
  print(sample_def %>% group_by(period = year >= 2000) %>%
    summarise(across(c(war_reg_season, raptor_defense),
      ~cor(.data[[metric]], .x, method="spearman", use="complete.obs"))))
}
# Remove each component and renormalize the rest.
for (component in components) {
  w <- tpvi_weights[[component]]
  reduced <- (matched$tpvi - w * matched[[component]]) / (1 - w)
  cat(component, "WAR without", cor(reduced, matched$war_reg_season, method="spearman"),
      "full", cor(matched$tpvi, matched$war_reg_season, method="spearman"), "\n")
}
