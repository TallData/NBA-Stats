library(dplyr)
source("R/seasons.R")
d <- classic_seasons("data/Stats_Extended_Before_2013") %>% filter(is.finite(tpvi))
ref <- read.csv("outputs/tpvi2/all_seasons.csv")
stopifnot(nrow(d)==19057, !anyDuplicated(d[c("playerID","year")]),
          all(abs(left_join(d,ref,by=c("playerID","year"))$hybrid-d$tpvi)<1e-8))
write.csv(d,commandArgs(TRUE)[1],row.names=FALSE)
