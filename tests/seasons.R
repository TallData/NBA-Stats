library(dplyr)
source("R/seasons.R")
seasons <- build_seasons("data/Stats_Extended_Before_2013")
unknown <- c(1946:1949, 1998, 2010:2025)
stopifnot(
  sum(seasons$year <= 2011) == 18295,
  !anyDuplicated(seasons[c("playerID", "year")]),
  sum(seasons$GP[seasons$year <= 2011]) == 1029284,
  all((seasons$all_star == "Unknown") == (seasons$year %in% unknown)),
  !any(model_rows(seasons)$year %in% unknown),
  # 1,405 unique appearances minus four zero-GP seasons in the 1950s
  # and Magic Johnson in 1991-92 (no regular season row).
  sum(seasons$all_star == "All-Star") == 1400
)

status <- function(id, season) {
  seasons$all_star[seasons$playerID == id & seasons$year == season]
}
stopifnot(
  identical(status("jamesle01", 2010), "Unknown"),
  identical(status("onealsh01", 1993), "All-Star"),
  identical(status("johnsma01", 1979), "All-Star"),
  identical(status("johnsma02", 1979), "All-Star"),
  identical(status("johnsma01", 1984), "Not All-Star"),
  identical(status("johnsma02", 1984), "All-Star")
)

iverson <- filter(seasons, playerID == "iversal01", year == 2006)
stopifnot(
  nrow(iverson) == 1, iverson$GP == 65, iverson$points == 1709,
  iverson$points_per_game == 1709 / 65,
  setequal(strsplit(iverson$tmID, "/")[[1]], c("PHI", "DEN"))
)

rated <- filter(seasons, is.finite(per_rating))
averages <- rated %>% group_by(year) %>%
  summarise(rating = weighted.mean(per_rating, minutes))
qualified <- filter(rated, GP >= 20, minutes_per_game >= 10)
all_years <- rank_seasons(qualified, "per_rating")
peaks <- rank_seasons(qualified, "per_rating", TRUE)
stopifnot(
  min(rated$year) == 1951, all(rated$minutes > 0),
  all(abs(averages$rating - 15) < 1e-8),
  !anyDuplicated(peaks$playerID),
  identical(peaks, distinct(all_years, playerID, .keep_all = TRUE))
)

index <- filter(seasons, is.finite(tpvi))
parts <- as.matrix(index[names(tpvi_weights)])
stopifnot(
  nrow(index) > 0, all(index$GP >= 20, index$minutes_per_game >= 10),
  all(parts >= 0 & parts <= 100), abs(sum(tpvi_weights) - 1) < 1e-10,
  all(abs(index$tpvi - as.vector(parts %*% tpvi_weights)) < 1e-9),
  all(is.na(seasons$tpvi[seasons$GP < 20 | seasons$minutes_per_game < 10])),
  identical(percentile(c(1, 1, 3)), c(25, 25, 100)),
  !anyDuplicated(rank_seasons(index, "tpvi", TRUE)$playerID),
  identical(add_tpvi(select(seasons, -tpvi, -all_of(names(tpvi_weights))) %>%
    mutate(per_rating = 0, team_production_share = 0))$tpvi, seasons$tpvi)
)

modern <- filter(seasons, year >= 2012)
careers <- career_ranks(seasons)
stopifnot(
  identical(sort(unique(modern$year)), 2012:2025),
  nrow(modern) == 7411, sum(is.finite(modern$tpvi)) == 5436,
  all(is.finite(modern$team_points)), all(modern$hall_of_fame == "Unknown"),
  sum(modern$points) == sum(read.csv("data/modern/teams.csv")$o_pts),
  identical(filter(careers, playerID == "jamesle01")$seasons, 23L),
  identical(filter(careers, playerID == "curryst01")$seasons, 16L),
  filter(modern, playerID == "curryst01", year == 2015)$points == 2375,
  filter(modern, playerID == "jamesle01", year == 2012)$points == 2036,
  filter(modern, playerID == "morrima03", year == 2012)$player_name == "Markieff Morris"
)
