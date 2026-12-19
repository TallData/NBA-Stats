# Rscript scripts/hybrid_study.R /tmp/nba.zip /tmp/raptor.csv
library(dplyr)
source("R/seasons.R")
args <- commandArgs(TRUE)
data_dir <- "data/Stats_Extended_Before_2013"
s <- build_seasons(data_dir) %>% filter(is.finite(tpvi))
key <- read.csv("data/modern/key.csv") %>% select(sourceID,bioID)
archive <- function(name) read.csv(unz(args[1], name))
awards <- read.csv(file.path(data_dir,"basketball_awards_players.csv")) %>%
  filter(lgID=="NBA",award=="Most Valuable Player") %>% select(playerID,year)
recent <- archive("Player Award Shares.csv") %>%
  filter(award=="nba mvp",winner=="TRUE",season>=2013,season<=2026) %>%
  inner_join(key,by=c("player_id"="sourceID")) %>% transmute(playerID=bioID,year=season-1)
winners <- bind_rows(awards,recent) %>% mutate(mvp=TRUE)
advanced <- archive("Advanced.csv") %>%
  filter(between(season,2013,2026)) %>% group_by(player_id,season) %>%
  filter(n()==1 | grepl("TM$",team)) %>% ungroup() %>%
  inner_join(key,by=c("player_id"="sourceID")) %>%
  transmute(playerID=bioID,year=season-1,bpm,ws,dbpm,pos)
unique_names <- function(d) d %>% group_by(year,player_name) %>% filter(n()==1) %>% ungroup()
war <- read.csv(args[2]) %>% transmute(year=season-1, player_name,war_reg_season) %>% unique_names()
history <- s %>% filter(year<2012) %>% unique_names() %>%
  inner_join(war,by=c("player_name","year")) %>% select(playerID,year,war_reg_season)
s <- s %>% left_join(advanced,by=c("playerID","year")) %>%
  left_join(history,by=c("playerID","year")) %>%
  left_join(winners,by=c("playerID","year")) %>%
  group_by(year) %>% mutate(
    exposure=minutes*shot_tempo,
    z_points=season_z(points/exposure),
    security=season_z(-safe_divide(turnovers,fgAttempted+.44*ftAttempted+assists+turnovers)),
    boards=season_z(rebounds/exposure),
    z_possession=if_else(year>=1977 & is.finite(security),.75*boards+.25*security,boards),
    z_all=as.vector(cbind(z_points,season_z(true_shooting),season_z(assists/exposure),
      z_possession,season_z(minutes_per_game),season_z(GP)) %*% tpvi_weights),
    top_bpm=min_rank(desc(bpm))<=10,
    group=case_when(grepl("^[PS]G",pos)~"G",grepl("^[PS]F",pos)~"F",startsWith(pos,"C")~"C")
  ) %>% ungroup()
stopifnot(!anyDuplicated(s[c("year","playerID")]),sum(s$mvp,na.rm=TRUE)==nrow(winners))
print(s %>% summarise(n=n(),war=sum(is.finite(war_reg_season)),bpm=sum(is.finite(bpm)),mvp=sum(mvp,na.rm=T)))
rho <- function(x,y) if(sum(is.finite(y))>2) cor(x,y,method="spearman",use="complete.obs") else NA_real_
evaluate <- function(target,alpha,scale=20) {
  candidate <- if(target=="all") 50+scale*s$z_all else s$tpvi+tpvi_weights["scoring"]*(50+scale*s$z_points-s$scoring)
  # Compare with a linear compression of percentiles, and hold dispersion fixed.
  if(target=="linear") candidate <- s$tpvi + tpvi_weights["scoring"] *
    (50 + scale*season_z(s$scoring) - s$scoring)
  if(target=="matched") {
    raw <- (1-alpha)*s$scoring + alpha*(50+scale*s$z_points)
    matched <- ave(raw,s$year,FUN=season_z)*ave(s$scoring,s$year,FUN=sd)+50
    candidate <- s$tpvi + tpvi_weights["scoring"]*(matched-s$scoring)/alpha
  }
  d <- s %>% mutate(score=(1-alpha)*tpvi+alpha*candidate) %>%
    group_by(year) %>% mutate(place=min_rank(desc(score))) %>% ungroup()
  yearly <- d %>% group_by(year) %>% summarise(
    war=rho(score,war_reg_season),bpm=rho(score,bpm),ws=rho(score,ws),def=rho(score,dbpm),
    hits=if(any(is.finite(bpm))) sum(top_bpm & place<=10,na.rm=TRUE) else NA_real_,
    gap=max(score)-sort(score,decreasing=TRUE)[10])
  k <- filter(d,playerID=="bryanko01",year==2005)
  pos <- d %>% filter(!is.na(group)) %>% group_by(group) %>% summarise(rate=mean(place<=10))
  if(alpha==0) baseline <<- yearly
  data.frame(target,alpha,scale,
    bpm_wins=sum(yearly$bpm>baseline$bpm,na.rm=T),
    recent_delta=mean((yearly$bpm-baseline$bpm)[yearly$year>=2019]),
    early_delta=mean((yearly$bpm-baseline$bpm)[yearly$year>=2012 & yearly$year<2019]),
    war=mean(yearly$war,na.rm=T),bpm=mean(yearly$bpm,na.rm=T),
    ws=mean(yearly$ws,na.rm=T),def=mean(yearly$def,na.rm=T),hits=sum(yearly$hits,na.rm=T),
    mvp=sum(d$mvp & d$place<=5,na.rm=T),gap=median(yearly$gap),max=max(d$score),min=min(d$score),
    C=pos$rate[pos$group=="C"],G=pos$rate[pos$group=="G"],kobe=k$score,rank=k$place)
}
results <- bind_rows(evaluate("all",0),lapply(c("all","scoring"),function(t)
  bind_rows(lapply(c(.10,.25,.50),function(a) evaluate(t,a)))))
results <- bind_rows(results,evaluate("scoring",.25,15),evaluate("scoring",.25,25),
  evaluate("scoring",.5,15),evaluate("scoring",.5,25),evaluate("linear",.5),evaluate("matched",.5))
print(results,digits=4)
print(filter(s,year==2005) %>% slice_max(z_points,n=3) %>% select(player_name,scoring,z_points,efficiency,playmaking,possession,responsibility,availability,tpvi),width=Inf)
write.csv(results,"outputs/hybrid_study.csv",row.names=FALSE)
