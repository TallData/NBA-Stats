# Run from repository root. Research outputs only.
library(dplyr)
source("R/seasons.R")
out <- "outputs/tpvi2"
dir.create(out, showWarnings = FALSE)
s <- build_seasons("data/Stats_Extended_Before_2013") %>%
  filter(is.finite(tpvi)) %>%
  group_by(year) %>%
  mutate(
    z = season_z(points / (minutes * shot_tempo)),
    blend = (scoring + 50 + 20 * z) / 2,
    restored = 50 + sd(scoring) * season_z(blend),
    hybrid = tpvi + tpvi_weights["scoring"] * (blend - scoring),
    matched = tpvi + tpvi_weights["scoring"] * (restored - scoring),
    hybrid_league_rank = min_rank(-hybrid),
    matched_league_rank = min_rank(-matched)
  ) %>% ungroup() %>% arrange(playerID, year)
checks <- s %>% group_by(year) %>%
  summarise(delta = sd(restored) - sd(scoring), center = mean(restored))
stopifnot(all(abs(checks$delta)<1e-8), all(abs(checks$center-50)<1e-8),
          !anyDuplicated(s[c("playerID","year")]), all(is.finite(s$hybrid)), all(is.finite(s$matched)))

compare <- function(data, name) {
  result <- data %>% mutate(hybrid_rank = min_rank(-hybrid),
    matched_rank = min_rank(-matched), gain_with_matched = hybrid_rank - matched_rank) %>%
    select(hybrid_rank, player_name, hybrid, matched_rank, matched, gain_with_matched,
           everything()) %>% arrange(hybrid_rank, playerID)
  stopifnot(!anyNA(result), all(diff(result$hybrid)<=0))
  write.csv(result, file.path(out,paste0(name,".csv")),row.names=FALSE)
  cat(name, nrow(result), "top 20 shared", sum(result$hybrid_rank<=20 & result$matched_rank<=20),
      "rho",cor(result$hybrid_rank,result$matched_rank), "\n")
  print(as.data.frame(result %>% filter(hybrid_rank<=1 | matched_rank<=1 | playerID=="bryanko01" & hybrid_rank==min(hybrid_rank[playerID=="bryanko01"])) %>% select(-playerID)))
}
compare(select(s,playerID,player_name,year,hybrid,matched,hybrid_league_rank,matched_league_rank),"all_seasons")
careers <- s %>% group_by(playerID,player_name) %>%
  summarise(seasons=n(), hybrid=sum(hybrid), matched=sum(matched),.groups="drop")
compare(careers,"career_total")
compare(careers %>% filter(seasons>=5) %>% mutate(across(c(hybrid,matched),~.x/seasons)),"career_average")
best <- function(d) {
  d %>% group_by(playerID,player_name) %>% arrange(year) %>%
    summarise(hybrid_start=year[which.max(hybrid)], matched_start=year[which.max(matched)],
              hybrid=max(hybrid), matched=max(matched),.groups="drop")
}
compare(best(s),"peak")
# Five successive rows span four years only if all five seasons qualify.
windows <- s %>% group_by(playerID) %>%
  mutate(end=lead(year,4), across(c(hybrid,matched),
    ~(.x+lead(.x)+lead(.x,2)+lead(.x,3)+lead(.x,4))/5)) %>%
  ungroup() %>% filter(end==year+4)
stopifnot(all(windows$end-windows$year==4))
compare(best(windows),"prime")
