setwd("app")
source("app.R")
stopifnot(grepl("Season leaders", as.character(ui(list(QUERY_STRING="")))),
          grepl("TallData Defensive Index",as.character(ui(list(QUERY_STRING="view=defense")))))
expected <- read.csv("../outputs/tpvi2/all_seasons.csv")
observed <- filter(player_seasons,is.finite(tpvi))
check <- inner_join(observed,expected,by=c("playerID","year"))
stopifnot(nrow(check)==19057,nrow(observed)==19057,all(abs(check$tpvi-check$hybrid)<1e-8))
for (metric in c("total","average","prime")) {
  target <- read.csv(paste0("../outputs/tpvi2/",if(metric=="prime") metric else paste0("career_",metric),".csv"))
  ranks <- careers[[paste0(metric,"_rank")]]
  stopifnot(sum(!is.na(ranks))==nrow(target),
            all(ranks[match(target$playerID,careers$playerID)]==target$hybrid_rank))
}
testServer(server, {
  session$setInputs(year_range=c(1951,2025), min_games=20, min_minutes=10,
    career_metric="prime_rank",metric="tpvi",best_only=FALSE,conference="All",
    player="jamesle01",opponent="jordami01",def_year="2020-21",def_pos="All")
  stopifnot(grepl("Wilt Chamberlain",output$leaderboard),grepl("Michael Jordan",output$comparison),
            grepl("Scoring",output$tpvi_detail),grepl("Ben Simmons",output$def_table),
            grepl("2020",output$career_leaders))
  session$setInputs(def_player=defense$player_id[defense$season=="2020-21"][1],best_only=TRUE)
  stopifnot(grepl("Versatility",output$def_detail$html),!anyDuplicated(ranked()$playerID))
})
