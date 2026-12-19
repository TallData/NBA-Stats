# Rscript scripts/final_tpvi.R /tmp/nba.zip /tmp/raptor.csv /tmp/teamsR.csv
source("scripts/audit_tpvi.R")
out <- "outputs/tpvi2/final"
dir.create(out,showWarnings=FALSE)
nba <- archive("End of Season Teams") %>% filter(type=="All-NBA",lg=="NBA") %>%
  distinct(player_id,year=season-1) %>% mutate(all_nba=TRUE)
x <- d %>% select(-events) %>%
  left_join(select(adjusted,playerID,year,events),by=c("playerID","year")) %>%
  left_join(nba,by=c("player_id","year")) %>%
  group_by(year) %>%
  mutate(A=hybrid,plus=if_else(is.na(events),A,.9*A+.1*events),
    aligned=if_else(is.na(events),A,mean(A)+sd(A)*season_z(plus)),
    rank_A=min_rank(-A),rank_plus=min_rank(-plus),pct_gain=percentile(plus)-percentile(A),
    top_A=rank_A<=floor(n()/10),top_plus=rank_plus<=floor(n()/10)) %>%
  ungroup() %>% arrange(playerID,year)
stopifnot(nrow(x)==19057,all(is.na(x$events)==(x$year<1977)),all(x$A[x$year<1977]==x$plus[x$year<1977]))
ranked <- function(t) t %>% mutate(A_rank=min_rank(-A),plus_rank=min_rank(-plus),
    gain=A_rank-plus_rank) %>% arrange(A_rank,playerID) %>%
    select(A_rank,player_name,A,plus_rank,plus,gain,everything())
compare <- function(s,label) {
  seasons <- ranked(select(s,playerID,player_name,year,A,plus,events))
  career <- s %>% group_by(playerID,player_name) %>%
    summarise(n=n(),covered=sum(is.finite(events)),A=sum(A),plus=sum(plus),.groups="drop")
  avg <- career %>% filter(n>=5) %>% mutate(A=A/n,plus=plus/n)
  prime <- s %>% group_by(playerID) %>% mutate(end=lead(year,4),
    across(c(A,plus),~(.x+lead(.x)+lead(.x,2)+lead(.x,3)+lead(.x,4))/5)) %>%
    filter(end==year+4) %>% group_by(playerID,player_name) %>%
    summarise(start_A=year[which.max(A)],start_plus=year[which.max(plus)],
      A=max(A),plus=max(plus),.groups="drop")
  tables <- list(seasons=seasons,total=ranked(career),average=ranked(avg),prime=ranked(prime))
  bind_rows(lapply(names(tables),function(k){
    t <- tables[[k]]
    stopifnot(!anyNA(t$plus),!anyNA(t$A))
    if(label=="fallback" || k=="seasons") {
      if(k=="seasons") {
        save_table(head(t,100),paste0(label,"_top100_A"))
        save_table(head(arrange(t,plus_rank),100),paste0(label,"_top100_plus"))
      } else save_table(t,k)
    }
    a <- t[1,]; b <- t[which.min(t$plus_rank),]
    data.frame(label,k,n=nrow(t),shared20=sum(t$A_rank<=20 & t$plus_rank<=20),
      shared100=sum(t$A_rank<=100 & t$plus_rank<=100),first_A=a$player_name,
      A=a$A,first_plus=b$player_name,plus=b$plus,
      old_A=if(k=="seasons")sum(t$year<1977 & t$A_rank<=100) else NA,
      old_plus=if(k=="seasons")sum(t$year<1977 & t$plus_rank<=100) else NA)
  }))
}
results <- bind_rows(compare(x,"fallback"),compare(filter(x,year>=1977),"covered"),
                     compare(mutate(x,plus=aligned),"aligned"))
save_table(results,"comparison")
aw <- x %>% filter(year>=1977,honor) %>%
  mutate(cohort=if_else(is.na(all_nba),"All-Defense only","Both teams")) %>%
  select(cohort,player_name,playerID,year,A,plus,rank_A,rank_plus,pct_gain,top_A,top_plus)
save_table(aw,"honors")
save_table(aw %>% group_by(cohort) %>% summarise(n=n(),mean_gain=mean(pct_gain),
   improve=sum(rank_A>rank_plus),top_A=sum(top_A),top_plus=sum(top_plus)),"cohorts")
onoff <- read.csv(args[3]) %>% filter(season_type=="RS",poss>0) %>%
  group_by(player_id,year=season-1) %>%
  summarise(def=weighted.mean(raptor_onoff_defense,poss),overall=weighted.mean(raptor_onoff_total,poss),
            possessions=sum(poss),.groups="drop")
matches <- inner_join(x,onoff,by=c("player_id","year")) %>% filter(is.finite(def),is.finite(overall))
external <- bind_rows(lapply(c(0,2000,4000),function(cutoff)
  filter(matches,possessions>=cutoff) %>% group_by(year) %>%
    summarise(min_poss=cutoff,n=n(),def_A=rho(A,def),def_plus=rho(plus,def),
       total_A=rho(A,overall),total_plus=rho(plus,overall),event_def=rho(events,def),
       .groups="drop")))
save_table(external,"onoff")
print(external %>% group_by(min_poss) %>% summarise(rows=sum(n),years=n(),
  wins=sum(def_plus>def_A),overall_wins=sum(total_plus>total_A),across(def_A:event_def,mean)),width=Inf)

# Earlier recorded events are available four years before the audit cutoff.
early <- d %>% filter(year>=1973) %>% group_by(year,pos) %>%
  mutate(events=if (is.na(first(pos)) || n()<5) events else
    (percentile(steals/minutes)+percentile(blocks/minutes))/2) %>% ungroup() %>%
  select(playerID,year,events)
extended <- x %>% select(-events) %>% left_join(early,by=c("playerID","year")) %>%
  mutate(plus=if_else(is.na(events),A,.9*A+.1*events))
stopifnot(all(is.na(extended$events)==(extended$year<1973)),
          all(extended$plus[x$year>=1977]==x$plus[x$year>=1977]))
sensitivity <- compare(extended,"from1973")
save_table(bind_rows(results,sensitivity),"comparison")
fairness <- bind_rows(fallback=x,from1973=extended,aligned=mutate(x,plus=aligned),.id="policy") %>%
  group_by(policy) %>% mutate(place_A=min_rank(-A),place_plus=min_rank(-plus)) %>%
  group_by(policy,band=case_when(year<1973~"before1973",year<1977~"1973-76",TRUE~"1977+")) %>%
  summarise(n=n(),top100_A=sum(place_A<=100),top100_plus=sum(place_plus<=100),
            sd_A=sd(A),sd_plus=sd(plus),.groups="drop")
save_table(fairness,"coverage")
future <- x %>% filter(year>=2013) %>%
  inner_join(mutate(onoff,year=year-1),by=c("player_id","year")) %>%
  filter(is.finite(def),is.finite(overall)) %>% group_by(year) %>%
  summarise(n=n(),def_A=rho(A,def),def_plus=rho(plus,def),total_A=rho(A,overall),
            total_plus=rho(plus,overall))
save_table(future,"next_year")
print(future %>% summarise(n_rows=sum(n),wins=sum(def_plus>def_A),across(def_A:total_plus,mean)))
stopifnot(nrow(matches)==3456,nrow(aw)==484,nrow(external)==27,
          nrow(future)==8,all(results$shared100<=100))
