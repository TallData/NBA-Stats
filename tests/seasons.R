library(dplyr)
source("R/seasons.R")
seasons <- build_seasons("data/Stats_Extended_Before_2013")
unknown <- c(1946:1949, 1998, 2010, 2011)
stopifnot(
  nrow(seasons) == 18295,
  !anyDuplicated(seasons[c("playerID", "year")]),
  sum(seasons$GP) == 1029284,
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
  identical(peaks, distinct(all_years, playerID, .keep_all = TRUE)),
  n_distinct(head(all_years$playerID, 20)) >
    n_distinct(head(rank_seasons(qualified, "tall_data_efficiency_score")$playerID, 20))
)
