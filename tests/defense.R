setwd("defense")
source("app.R")
testServer(defense_server, {
  for (yr in unique(defense$season)) {
    session$setInputs(def_year=yr,def_pos="All")
    stopifnot(nrow(pool())>=300)
    session$setInputs(def_pos="C")
    stopifnot(all(pool()$pos=="C"),nrow(pool())>0)
    session$setInputs(def_player=pool()$player_id[1])
    stopifnot(grepl("Rim protection",output$def_detail$html))
  }
})
