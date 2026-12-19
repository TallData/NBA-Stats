library(dplyr)
source("R/seasons.R")
seasons <- classic_seasons("data/Stats_Extended_Before_2013")
careers <- classic_careers(seasons)
write.csv(careers, "outputs/career_tpvi.csv", row.names = FALSE, na = "")
write.csv(seasons %>% filter(is.finite(tpvi)) %>%
            select(playerID, year, tmID, GP, points, rebounds, assists),
          "outputs/season_lines.csv", row.names = FALSE, na = "")
