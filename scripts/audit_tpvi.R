# Rscript scripts/audit_tpvi.R /tmp/nba.zip /tmp/raptor.csv
library(dplyr)
source("R/seasons.R")
args <- commandArgs(TRUE)
archive <- function(file) read.csv(unz(args[1], paste0(file,".csv")))
out <- "outputs/tpvi2"
save_table <- function(x,name) write.csv(x,file.path(out,paste0(name,".csv")),row.names=FALSE,na="")
s <- build_seasons("data/Stats_Extended_Before_2013") %>%
  filter(is.finite(tpvi)) %>%
  inner_join(read.csv(file.path(out,"all_seasons.csv")) %>% select(playerID,year,hybrid,matched),
             by=c("playerID","year"))
stopifnot(nrow(s)==19057,!anyDuplicated(s[c("playerID","year")]))
# Use aggregate rows for trades. Legacy IDs differ across sources, so require
# an unambiguous season box score match on both sides of the join.
totals <- archive("Player Totals") %>% filter(lg=="NBA") %>%
  group_by(player_id,season) %>% filter(n()==1 | grepl("TM$",team)) %>% ungroup() %>%
  transmute(year=season-1,player_id,pos,GP=g,points=pts,rebounds=trb,assists=ast)
keys <- c("year","GP","points","rebounds","assists")
unique_stats <- function(x) x %>% group_by(across(all_of(keys))) %>% filter(n()==1) %>% ungroup()
legacy <- unique_stats(filter(s,year<2012)) %>%
  inner_join(unique_stats(totals),by=keys) %>% select(playerID,year,player_id,pos)
modern <- filter(s,year>=2012) %>%
  inner_join(read.csv("data/modern/key.csv") %>% select(bioID,sourceID),by=c("playerID"="bioID")) %>%
  inner_join(totals,by=c("sourceID"="player_id","year")) %>%
  select(playerID,year,player_id=sourceID,pos)
advanced <- archive("Advanced") %>% filter(lg=="NBA",season>=2013) %>%
  group_by(player_id,season) %>% filter(n()==1 | grepl("TM$",team)) %>% ungroup() %>%
  transmute(year=season-1,player_id,bpm,dbpm,ws)
raptor <- read.csv(args[2]) %>% transmute(year=season-1,player_id,raptor_defense,war_reg_season)
honors <- archive("End of Season Teams") %>% filter(type=="All-Defense",lg=="NBA") %>%
  distinct(player_id,year=season-1) %>% mutate(honor=TRUE)
d <- s %>% left_join(bind_rows(legacy,modern),by=c("year","playerID")) %>%
  left_join(advanced,by=c("year","player_id")) %>%
  left_join(raptor,by=c("year","player_id")) %>%
  left_join(honors,by=c("year","player_id")) %>%
  mutate(decade=year%/%10*10,role=case_when(pos=="PG"~"Guard",pos %in% c("SG","SF")~"Wing",
      pos=="PF"~"PF",pos=="C"~"Center",TRUE~"Unknown")) %>%
  group_by(year) %>%
  mutate(events=(percentile(steals/minutes)+percentile(blocks/minutes))/2,
         bpm_pct=percentile(bpm)) %>% ungroup()
stopifnot(nrow(d)==nrow(s),all(is.finite(d$events[d$year>=1977])))
rho <- function(x,y) if(sum(is.finite(y))>5) cor(x,y,method="spearman",use="complete.obs") else NA_real_
trial <- function(model,w,data=d) {
  x <- data %>% filter(year>=1977 | w==0) %>%
    mutate(model=model,weight=w,score=(1-w)*.data[[model]]+w*events) %>%
    group_by(year) %>% mutate(top=min_rank(-score)<=floor(n()/10),pct=percentile(score)) %>% ungroup()
  x
}
pool <- bind_rows(lapply(c("hybrid","matched"),function(m)
  bind_rows(lapply(c(0,.05,.10,.15),function(w) trial(m,w)))))
base <- filter(pool,weight==0)
roles <- function(x) x %>% summarise(n=n(),mean_score=mean(score),top_rate=mean(top),
   bpm_gap=mean(pct-bpm_pct,na.rm=TRUE),.groups="drop")
save_table(roles(group_by(base,model,decade,role)),"roles_by_decade")
save_table(roles(group_by(base,model,pos)),"positions")
save_table(roles(group_by(filter(pool,year>=2012),model,weight,role)),"modern_roles")
eras <- base %>% group_by(model,playerID) %>% mutate(peak=row_number(-score)==1) %>%
  group_by(model) %>% mutate(place=min_rank(-score),peak_rank=min_rank(if_else(peak,-score,NA_real_))) %>%
  group_by(model,decade) %>% summarise(n=n(),top20=sum(place<=20),top100=sum(place<=100),
    top500=sum(place<=500),peaks=sum(peak),peak100=sum(peak_rank<=100,na.rm=TRUE),.groups="drop_last") %>%
  mutate(expected100=100*n/sum(n),ratio=top100/expected100,expected_peak100=100*peaks/sum(peaks))
save_table(eras,"eras")
evaluate_years <- function(pool) pool %>% filter(year>=1977) %>% group_by(model,weight,year) %>%
  summarise(n=n(),awards=sum(honor,na.rm=TRUE),hits=sum(top & honor,na.rm=TRUE),
    across(c(raptor_defense,war_reg_season,dbpm,bpm,ws),~rho(score,.x)),.groups="drop")
annual <- evaluate_years(pool)
save_table(annual,"defense_annual")
summarize_years <- function(annual) annual %>% group_by(model,weight) %>%
  summarise(across(c(raptor_defense,war_reg_season,dbpm,bpm,ws),~mean(.x,na.rm=TRUE)),
            awards=sum(awards),hits=sum(hits),.groups="drop")
summary <- summarize_years(annual)
save_table(summary,"defense")
print(summary,width=Inf)
print(eras,width=Inf,n=16)
print(roles(group_by(base,model,role)))

# Sensitivity test using the five original positions, not the grouped roles.
adjusted <- d %>% filter(year>=1977) %>% group_by(year,pos) %>%
  mutate(events=if (is.na(first(pos)) || n()<5) events else
    (percentile(steals/minutes)+percentile(blocks/minutes))/2) %>% ungroup()
relative <- bind_rows(lapply(c("hybrid","matched"),function(m)
  bind_rows(lapply(c(.05,.10,.15),function(w) trial(m,w,adjusted)))))
save_table(roles(group_by(filter(relative,year>=2012),model,weight,role)),"relative_roles")
relative_years <- evaluate_years(relative)
save_table(relative_years,"relative_annual")
save_table(summarize_years(relative_years),"relative_defense")
stopifnot(nrow(annual)==49*8,nrow(relative_years)==49*6,
          all(eras %>% summarise(valid=sum(n)==19057 && sum(top100)==100 &&
            sum(peak100)==100) %>% pull(valid)))
