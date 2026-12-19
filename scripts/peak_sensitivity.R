# Retrospective diagnostics only. No published scores are changed.
library(dplyr)
source("R/seasons.R")
scores <- classic_seasons("data/Stats_Extended_Before_2013") %>%
  filter(is.finite(tpvi)) %>% group_by(year) %>%
  mutate(boards = percentile(rebounds / (minutes * shot_tempo)),
         assist_z = season_z(assists / (minutes * shot_tempo)),
         security = safe_divide(turnovers, fgAttempted + .44 * ftAttempted + assists + turnovers),
         board_weight = .17 * if_else(year >= 1977 & is.finite(security), .75, 1),
         half_boards = tpvi + board_weight * (50 - boards) / 2,
         hybrid_assists = tpvi + .17 * (50 + 20 * assist_z - playmaking) / 2,
         both = half_boards + hybrid_assists - tpvi) %>% ungroup()
for (metric in c("tpvi","half_boards","hybrid_assists","both")) {
  peaks <- scores %>% group_by(playerID) %>%
    slice_max(.data[[metric]], n=1, with_ties=FALSE) %>% ungroup() %>%
    mutate(rank=min_rank(-.data[[metric]]))
  print(peaks %>% filter(playerID %in% c("johnsma02","bryanko01")) %>%
          select(player_name,year,rank,boards,assist_z,all_of(metric)))
}
