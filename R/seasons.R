safe_divide <- function(numerator, denominator) {
  ifelse(is.na(denominator) | denominator == 0, NA_real_, numerator / denominator)
}

season_z <- function(value) {
  value_sd <- sd(value, na.rm = TRUE)

  if (is.na(value_sd) || value_sd == 0) {
    return(rep(0, length(value)))
  }

  (value - mean(value, na.rm = TRUE)) / value_sd
}


# Use the same box-score categories across eras. Team shooting possessions
# per player-minute proxy tempo where full possession records are absent.
rate_seasons <- function(data) {
  data %>%
    group_by(year) %>%
    mutate(
      production = points + 0.4 * fgMade - 0.7 * fgAttempted -
        0.4 * (ftAttempted - ftMade) + 0.45 * rebounds + 0.7 * assists - 0.4 * PF,
      rate = safe_divide(production, minutes * shot_tempo),
      per_rating = 15 * rate / weighted.mean(rate, minutes, na.rm = TRUE),
      per_rating = if_else(is.finite(per_rating), per_rating, NA_real_)
    ) %>%
    ungroup() %>%
    select(-production, -rate)
}

build_seasons <- function(data_dir) {
  players <- read.csv(file.path(data_dir, "basketball_players.csv"))
  player_key <- read.csv(file.path(data_dir, "basketball_master.csv"))
  teams <- read.csv(file.path(data_dir, "basketball_teams.csv"))
  all_stars <- read.csv(file.path(data_dir, "basketball_player_allstar.csv"))
  hall_of_fame <- read.csv(file.path(data_dir, "basketball_hof.csv"))

  modern <- file.path(dirname(data_dir), "modern")
  players <- bind_rows(players, read.csv(file.path(modern, "players.csv")) %>%
                         mutate(lgID = "NBA"))
  teams <- bind_rows(teams, read.csv(file.path(modern, "teams.csv")) %>%
                       mutate(lgID = "NBA"))
  newcomers <- read.csv(file.path(modern, "key.csv"), fileEncoding = "UTF-8") %>%
    filter(startsWith(bioID, "modern_")) %>%
    mutate(lastName = "")
  player_key <- bind_rows(player_key, newcomers)

  # The game log and player table use different IDs for some players.
  # Magic and Marques even share an ID in the 1979 game log.
  aliases <- c(
    anderke02="anderke01", antonca01="anthoca01", beattze01="beatyze01",
    eddleth01="eddledi01", floyder01="floydsl01", ginobma01="ginobem01",
    hazzawa01="abdulma01", johnske01="johnske02", johnsla01="johnsla02",
    johnsne02="johnsne01", jonesed01="jonesed02", leverla01="leverfa01",
    lewisra01="lewisra02", maravpe02="maravpe01", "o'neaje01"="onealje01",
    "o'neash01"="onealsh01", oneaje01="onealje01", oneash01="onealsh01",
    oneash11="onealsh01", paxsoji01="paxsoji02", rutlaje01="rulanje01",
    szczewa01="szczewa02", thomsda01="thompda01", walkean01="walkean02",
    willike01="willike02"
  )
  all_star_flags <- all_stars %>%
    filter(league_id == "NBA", games_played > 0) %>%
    transmute(
      playerID = case_when(
        last_name == "Johnson" & first_name == "Magic" ~ "johnsma02",
        last_name == "Johnson" & first_name == "Marques" ~ "johnsma01",
        TRUE ~ coalesce(aliases[player_id], player_id)
      ),
      year = season_id,
      all_star = "All-Star"
    ) %>%
    distinct()

  hall_of_fame_flags <- hall_of_fame %>%
    filter(category == "Player", !is.na(hofID), hofID != "") %>%
    transmute(playerID = hofID, hall_of_fame = "Hall of Fame") %>%
    distinct(playerID, .keep_all = TRUE)

  tempo <- players %>%
    filter(lgID == "NBA", GP > 0) %>%
    group_by(year, tmID) %>%
    summarise(shot_tempo = safe_divide(sum(fgAttempted + 0.44 * ftAttempted),
                                       sum(minutes)), .groups = "drop")

  player_seasons <- players %>%
    filter(lgID == "NBA", GP > 0) %>%
    left_join(
      player_key %>%
        transmute(
          playerID = bioID,
          player_name = trimws(paste(useFirst, lastName)),
          position = pos
        ),
      by = "playerID"
    ) %>%
    left_join(
      teams %>%
        filter(lgID == "NBA") %>%
        transmute(
          year,
          tmID,
          conference = confID,
          team_points = o_pts,
          team_fga = o_fga,
          team_assists = o_asts
        ),
      by = c("year", "tmID")
    ) %>%
    left_join(tempo, by = c("year", "tmID")) %>%
    group_by(playerID, year) %>%
    summarise(
      player_name = first(player_name),
      position = first(position),
      tmID = paste(unique(tmID), collapse = "/"),
      conference = if (n_distinct(conference) == 1) first(conference) else "Multiple",
      # Estimate a blended full-season team denominator for traded players.
      across(c(team_points, team_fga, team_assists), ~ weighted.mean(.x, GP)),
      shot_tempo = weighted.mean(shot_tempo, minutes),
      across(c(GP, PF, minutes, points, rebounds, assists, steals, blocks, turnovers,
               fgAttempted, fgMade, ftAttempted, ftMade), sum),
      .groups = "drop"
    ) %>%
    left_join(all_star_flags, by = c("playerID", "year")) %>%
    left_join(hall_of_fame_flags, by = "playerID") %>%
    mutate(
      player_name = ifelse(player_name == "" | is.na(player_name), playerID, player_name),
      era = paste0(floor(year / 10) * 10, "s"),
      all_star = case_when(
        !year %in% all_star_flags$year ~ "Unknown",
        is.na(all_star) ~ "Not All-Star",
        TRUE ~ all_star
      ),
      hall_of_fame = case_when(year >= 2012 ~ "Unknown", is.na(hall_of_fame) ~ "Not Hall of Fame", TRUE ~ hall_of_fame),
      minutes_per_game = safe_divide(minutes, GP),
      points_per_game = safe_divide(points, GP),
      rebounds_per_game = safe_divide(rebounds, GP),
      assists_per_game = safe_divide(assists, GP),
      steals_per_game = safe_divide(steals, GP),
      blocks_per_game = safe_divide(blocks, GP),
      turnovers_per_game = safe_divide(turnovers, GP),
      field_goal_attempts_per_game = safe_divide(fgAttempted, GP),
      points_per_48 = safe_divide(points, minutes) * 48,
      true_shooting = safe_divide(points, 2 * (fgAttempted + 0.44 * ftAttempted)),
      assist_turnover = safe_divide(assists, turnovers),
      team_point_share = safe_divide(points, team_points),
      team_assist_share = safe_divide(assists, team_assists),
      team_shot_share = safe_divide(fgAttempted, team_fga),
      team_production_share = rowMeans(
        cbind(team_point_share, team_assist_share, team_shot_share),
        na.rm = TRUE
      ),
      simple_efficiency = safe_divide(
        points + rebounds + assists + steals + blocks - (fgAttempted - fgMade) -
          (ftAttempted - ftMade) - turnovers,
        GP
      )
    ) %>%
    group_by(year) %>%
    mutate(
      tall_data_efficiency_score = 50 + 10 * (
        0.30 * season_z(points_per_game) +
          0.18 * season_z(assists_per_game) +
          0.18 * season_z(rebounds_per_game) +
          0.12 * season_z(minutes_per_game) +
          0.15 * season_z(team_production_share) +
          0.12 * season_z(true_shooting) -
          0.14 * season_z(turnovers_per_game) -
          0.10 * season_z(field_goal_attempts_per_game)
      )
    ) %>%
    ungroup() %>%
    filter(!is.na(year), !is.na(GP), GP > 0)
  add_tpvi(rate_seasons(player_seasons))
}

model_features <- c(
  "tall_data_efficiency_score",
  "points_per_game",
  "rebounds_per_game",
  "assists_per_game",
  "turnovers_per_game",
  "field_goal_attempts_per_game",
  "minutes_per_game",
  "team_production_share",
  "true_shooting"
)

model_rows <- function(player_seasons) {
  player_seasons %>%
    filter(all_star != "Unknown", if_all(all_of(model_features), is.finite)) %>%
    mutate(all_star_flag = all_star == "All-Star")
}

rank_seasons <- function(data, metric, best_only = FALSE) {
  ranked <- data %>%
    filter(is.finite(.data[[metric]])) %>%
    arrange(desc(.data[[metric]]), desc(minutes), playerID, year)
  if (best_only) distinct(ranked, playerID, .keep_all = TRUE) else ranked
}

initial_weights <- c(scoring = .25, efficiency = .20, playmaking = .15,
                  possession = .15, responsibility = .15, availability = .10)

# Preserve relative weights among the five other components.
tpvi_weights <- initial_weights * .85 / .75
tpvi_weights["scoring"] <- .15

# Average ranks give tied players identical credit.
percentile <- function(x) {
  n <- sum(is.finite(x))
  if (n < 2) return(ifelse(is.finite(x), 50, NA_real_))
  100 * (rank(replace(x, !is.finite(x), NA), na.last = "keep") - 1) / (n - 1)
}

add_tpvi <- function(data) {
  eligible <- data %>%
    filter(GP >= 20, minutes_per_game >= 10, is.finite(true_shooting),
           is.finite(shot_tempo), shot_tempo > 0) %>%
    group_by(year) %>%
    mutate(
      exposure = minutes * shot_tempo,
      scoring = percentile(points / exposure),
      efficiency = percentile(true_shooting),
      playmaking = percentile(assists / exposure),
      boards = percentile(rebounds / exposure),
      security = percentile(-safe_divide(turnovers,
        fgAttempted + .44 * ftAttempted + assists + turnovers)),
      possession = if_else(year >= 1977 & is.finite(security),
                           .75 * boards + .25 * security, boards),
      # Rotation workload avoids explicitly rewarding scoring a second time.
      responsibility = percentile(minutes_per_game),
      availability = percentile(GP)
    ) %>%
    ungroup()
  eligible$tpvi <- as.vector(as.matrix(eligible[names(tpvi_weights)]) %*% tpvi_weights)
  left_join(data, select(eligible, playerID, year, all_of(names(tpvi_weights)), tpvi),
            by = c("playerID", "year"))
}

career_ranks <- function(seasons) {
  careers <- seasons %>%
    filter(is.finite(tpvi)) %>%
    group_by(playerID, player_name) %>%
    summarise(first_year = min(year), last_year = max(year), seasons = n(),
              average = mean(tpvi), total = sum(tpvi), .groups = "drop") %>%
    mutate(total_rank = min_rank(desc(total)),
           average_rank = min_rank(desc(if_else(seasons >= 5, average, NA_real_))),
           across(c(average, total), ~ round(.x, 2))) %>%
    arrange(total_rank)
  stopifnot(!anyDuplicated(careers$playerID))
  careers
}

# Production score. Keep the percentile-only inputs intact for reproducible research.
classic_seasons <- function(data_dir) {
  x <- build_seasons(data_dir)
  scores <- x %>% filter(is.finite(tpvi)) %>% group_by(year) %>%
    mutate(scoring = (scoring + 50 + 20 * season_z(points / (minutes * shot_tempo))) / 2) %>%
    ungroup()
  scores$tpvi <- as.vector(as.matrix(scores[names(tpvi_weights)]) %*% tpvi_weights)
  bind_rows(scores, filter(x, !is.finite(tpvi))) %>% arrange(playerID, year)
}

classic_careers <- function(x) {
  rated <- x %>% filter(is.finite(tpvi)) %>% arrange(playerID, year) %>% group_by(playerID)
  peaks <- rated %>% summarise(peak_year = year[which.max(tpvi)], peak = max(tpvi))
  primes <- rated %>%
    mutate(end = lead(year, 4),
           value = (tpvi + lead(tpvi) + lead(tpvi, 2) + lead(tpvi, 3) + lead(tpvi, 4)) / 5) %>%
    filter(end == year + 4) %>%
    summarise(prime_start = year[which.max(value)], prime = max(value))
  career_ranks(x) %>% left_join(peaks, by = "playerID") %>% left_join(primes, by = "playerID") %>%
    mutate(peak_rank = min_rank(-peak), prime_rank = min_rank(-prime),
           across(c(peak, prime), ~ round(.x, 2)))
}
