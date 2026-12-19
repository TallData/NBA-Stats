library(shiny)
library(dplyr)
library(ggplot2)

source("../R/seasons.R", local = TRUE)

plot_top_efficiency_seasons <- function(data, best_only = FALSE) {
  top_seasons <- rank_seasons(data, "tpvi", best_only) %>%
    head(20) %>%
    mutate(season_label = sprintf("%s   %d–%02d", player_name, year, (year + 1) %% 100))

  ggplot(top_seasons, aes(x = reorder(season_label, tpvi), y = tpvi)) +
    geom_col(width = 0.72, fill = "#175878") +
    geom_hline(yintercept = 50, colour = "#ED983B", linetype = "dashed") +
    geom_text(aes(label = sprintf("%.1f", tpvi)), hjust = -0.2, size = 3.5) +
    scale_y_continuous(expand = expansion(mult = c(0, 0.12))) +
    coord_flip() +
    labs(
      x = NULL, y = "TPVI",
      title = if (best_only) "Peak seasons by player" else "Top TPVI seasons",
      subtitle = "TallData Player Value Index  •  Reference line at 50"
    ) +
    theme_minimal(base_size = 13)
}

plot_efficiency_by_era <- function(data) {
  ggplot(
    data %>% filter(!is.na(tpvi), !is.na(era)),
    aes(x = era, y = tpvi)
  ) +
    geom_boxplot(fill = "#d8e7f3", color = "#264653", outlier.alpha = 0.15) +
    stat_summary(fun = median, geom = "point", color = "#d1495b", size = 2.5) +
    labs(
      x = "Era",
      y = "TPVI",
      title = "TPVI by Era"
    ) +
    theme_minimal(base_size = 13)
}

plot_all_star_clusters <- function(data) {
  cluster_data <- data %>%
    filter(if_all(all_of(model_features), ~ !is.na(.x)))

  req(nrow(cluster_data) > 2)

  cluster_projection <- prcomp(cluster_data[, model_features], center = TRUE, scale. = TRUE)
  cluster_data$pc1 <- cluster_projection$x[, 1]
  cluster_data$pc2 <- cluster_projection$x[, 2]

  ggplot(cluster_data, aes(x = pc1, y = pc2, color = all_star)) +
    geom_point(alpha = 0.58, size = 2) +
    labs(
      x = "Player profile axis 1",
      y = "Player profile axis 2",
      color = "Selection",
      title = "All-Star vs Non-All-Star Player Clusters"
    ) +
    theme_minimal(base_size = 13)
}

plot_team_production_share <- function(data) {
  ggplot(
    data %>% filter(!is.na(team_production_share), !is.na(tpvi)),
    aes(x = team_production_share, y = tpvi, color = all_star)
  ) +
    geom_point(alpha = 0.58, size = 2) +
    geom_smooth(method = "lm", se = FALSE, color = "#222222", linewidth = 0.7) +
    scale_x_continuous(labels = scales::percent_format(accuracy = 1)) +
    labs(
      x = "Share of team production",
      y = "TPVI",
      color = "Selection",
      title = "Team Production Share vs Player Value"
    ) +
    theme_minimal(base_size = 13)
}

plot_similar_player_map <- function(data, selected_player) {
  map_data <- data %>%
    filter(if_all(all_of(model_features), ~ !is.na(.x)))

  req(nrow(map_data) > 2)

  similar_projection <- prcomp(map_data[, model_features], center = TRUE, scale. = TRUE)
  map_data$pc1 <- similar_projection$x[, 1]
  map_data$pc2 <- similar_projection$x[, 2]
  map_data$is_selected <- map_data$player_name == selected_player

  selected_points <- map_data %>% filter(is_selected)
  if (nrow(selected_points) > 0) {
    selected_center <- colMeans(selected_points[, c("pc1", "pc2")])
    map_data$distance_to_selected <- sqrt(
      (map_data$pc1 - selected_center[["pc1"]])^2 +
        (map_data$pc2 - selected_center[["pc2"]])^2
    )
  } else {
    map_data$distance_to_selected <- NA_real_
  }

  similar_labels <- map_data %>%
    filter(!is_selected, !is.na(distance_to_selected)) %>%
    arrange(distance_to_selected) %>%
    head(8)

  ggplot(map_data, aes(x = pc1, y = pc2)) +
    geom_point(aes(color = all_star), alpha = 0.4, size = 2) +
    geom_point(
      data = selected_points,
      color = "#111111",
      fill = "#ffcc33",
      shape = 21,
      size = 4,
      stroke = 1.2
    ) +
    geom_text(
      data = similar_labels,
      aes(label = paste(player_name, year, sep = "\n")),
      size = 3,
      check_overlap = TRUE,
      vjust = -0.8
    ) +
    labs(
      x = "Similarity axis 1",
      y = "Similarity axis 2",
      color = "Selection",
      title = "Similar Player Map"
    ) +
    theme_minimal(base_size = 13)
}

data_dir <- file.path("..", "data", "Stats_Extended_Before_2013")
player_seasons <- build_seasons(data_dir)
careers <- career_ranks(player_seasons)
available_years <- sort(unique(player_seasons$year))
model_data <- model_rows(player_seasons)

set.seed(42)
train_rows <- sample(seq_len(nrow(model_data)), size = floor(0.7 * nrow(model_data)))
train_data <- model_data[train_rows, ]
test_data <- model_data[-train_rows, ]

all_star_logistic_model <- glm(
  all_star_flag ~ tall_data_efficiency_score + points_per_game + rebounds_per_game +
    assists_per_game + turnovers_per_game + field_goal_attempts_per_game +
    minutes_per_game + team_production_share + true_shooting,
  data = train_data,
  family = binomial()
)

test_predictions <- test_data %>%
  mutate(
    logistic_probability = predict(all_star_logistic_model, newdata = test_data, type = "response"),
    logistic_prediction = ifelse(logistic_probability >= 0.5, "Predicted All-Star", "Predicted Non-All-Star"),
    actual_outcome = ifelse(all_star_flag, "Actual All-Star", "Actual Non-All-Star")
  )

random_forest_available <- requireNamespace("randomForest", quietly = TRUE)

if (random_forest_available) {
  all_star_random_forest <- randomForest::randomForest(
    as.factor(all_star_flag) ~ tall_data_efficiency_score + points_per_game + rebounds_per_game +
      assists_per_game + turnovers_per_game + field_goal_attempts_per_game +
      minutes_per_game + team_production_share + true_shooting,
    data = train_data,
    ntree = 300
  )

  rf_probabilities <- predict(all_star_random_forest, newdata = test_data, type = "prob")[, "TRUE"]

  test_predictions <- test_predictions %>%
    mutate(
      random_forest_probability = rf_probabilities,
      random_forest_prediction = ifelse(
        random_forest_probability >= 0.5,
        "Predicted All-Star",
        "Predicted Non-All-Star"
      )
    )
} else {
  test_predictions <- test_predictions %>%
    mutate(
      random_forest_probability = NA_real_,
      random_forest_prediction = "Install randomForest"
    )
}

ui <- fluidPage(
  titlePanel("NBA Legacy Lab"),
  tags$p(
    "Explore historical NBA player value, compare eras, and predict All-Star-level production."
  ),
  tags$p(
    "TallData Player Value Index (TPVI) compares each season with its peers. Defensive coverage is limited."
  ),
  sidebarLayout(
    sidebarPanel(
      sliderInput(
        "year_range",
        "Season range",
        min = min(available_years),
        max = max(available_years),
        value = range(available_years),
        sep = ""
      ),
      selectInput(
        "conference",
        "Conference",
        choices = c("All", sort(na.omit(unique(player_seasons$conference)))),
        selected = "All"
      ),
      numericInput("min_games", "Minimum games played", value = 20, min = 1, max = 82),
      numericInput("min_minutes", "Minimum minutes per game", value = 10, min = 0, max = 48),
      selectInput(
        "metric",
        "Leaderboard metric",
        choices = c(
          "TallData Player Value Index" = "tpvi",
          "Simple efficiency" = "simple_efficiency",
          "Points per game" = "points_per_game",
          "Points per 48" = "points_per_48",
          "True shooting" = "true_shooting",
          "Assist / turnover" = "assist_turnover",
          "Team point share" = "team_point_share"
        ),
        selected = "tpvi"
      ),
      checkboxInput("best_only", "Best season per player", FALSE),
      selectInput("player", "Highlight player", choices = NULL),
      width = 3
    ),
    mainPanel(
      tabsetPanel(
        tabPanel(
          "Leaderboard",
          h3("Top value seasons"),
          tags$p("TPVI combines six season percentiles on a 0–100 scale. Provisional weights. Minimum 20 games and 10 minutes per game from 1951–52. See Player Detail for the breakdown."),
          tableOutput("leaderboard")
        ),
        tabPanel(
          "Career TPVI",
          h3("Career leaders through 2025–26"),
          tags$p("These rankings use all qualifying seasons regardless of sidebar filters. Averages require five rated seasons. Totals sum season scores and reward longevity."),
          radioButtons("career_metric", NULL, c("Total" = "total_rank", "Average" = "average_rank"), inline = TRUE),
          tableOutput("career_leaders")
        ),
        tabPanel(
          "Value Map",
          h3("Scoring vs. TPVI"),
          plotOutput("efficiency_plot", height = 520)
        ),
        tabPanel(
          "Recognition Gap",
          h3("TPVI by recognition outcome"),
          tags$p("All-Star game appearances stop in 2009–10. Later seasons have unknown recognition status."),
          plotOutput("all_star_plot", height = 360),
          plotOutput("hall_of_fame_plot", height = 360)
        ),
        tabPanel(
          "Visual Stories",
          h3("Top 20 TPVI seasons"),
          plotOutput("top_efficiency_seasons_plot", height = 620),
          h3("TPVI by era"),
          plotOutput("efficiency_by_era_plot", height = 420),
          h3("All-Star vs non-All-Star player clusters"),
          plotOutput("all_star_clusters_plot", height = 520),
          h3("Team production share"),
          plotOutput("team_production_share_plot", height = 520),
          h3("Similar player map"),
          plotOutput("similar_player_map_plot", height = 520)
        ),
        tabPanel(
          "All-Star Predictor",
          h3("Model performance"),
          tags$p("This retrospective model uses full-season totals and recorded All-Star game appearances. Seasons without game records are excluded. Selected players who missed the game may appear as nonparticipants."),
          tableOutput("model_summary"),
          h3("Logistic regression confusion matrix"),
          tableOutput("logistic_confusion"),
          h3("Random forest confusion matrix"),
          tableOutput("random_forest_confusion"),
          h3("Who should have been an All-Star?"),
          tags$p("These players had high model scores but no recorded appearance that season."),
          tableOutput("should_have_been_all_stars"),
          h3("Top prediction misses"),
          tableOutput("top_prediction_misses")
        ),
        tabPanel(
          "Player Detail",
          h3(textOutput("player_heading")),
          tableOutput("player_summary"),
          h4("TPVI by season"),
          tags$p("Each component is a percentile among qualifying players. Role measures minutes per game. Possession uses rebounding and adds ball security from 1977–78. These measures do not capture all defense."),
          tableOutput("tpvi_detail"),
          plotOutput("player_trend", height = 420)
        )
      ),
      width = 9
    )
  )
)

server <- function(input, output, session) {
  filtered_data <- reactive({
    data <- player_seasons %>%
      filter(
        year >= input$year_range[1],
        year <= input$year_range[2],
        GP >= input$min_games,
        is.na(minutes_per_game) | minutes_per_game >= input$min_minutes
      )

    if (input$conference != "All") {
      data <- data %>% filter(conference == input$conference)
    }

    data
  })

  observe({
    choices <- filtered_data() %>%
      arrange(player_name) %>%
      distinct(player_name) %>%
      pull(player_name)

    selected <- if (length(choices) > 0) choices[1] else character(0)
    updateSelectizeInput(session, "player", choices = choices, selected = selected, server = TRUE)
  })

  output$career_leaders <- renderTable({
    req(input$career_metric)
    careers %>%
      filter(.data[[input$career_metric]] <= 20) %>%
      arrange(.data[[input$career_metric]]) %>%
      transmute(Rank = .data[[input$career_metric]], Player = player_name,
                Seasons = seasons, Average = average, Total = total)
  }, digits = 2, striped = TRUE)

  output$leaderboard <- renderTable({
    req(input$metric)

    ranked <- rank_seasons(filtered_data(), input$metric, isTRUE(input$best_only))
    validate(need(nrow(ranked), "No rated seasons match these filters. Try a wider range or another metric."))
    ranked %>%
      transmute(
        Season = year,
        Player = player_name,
        `TPVI` = round(tpvi, 1),
        Team = tmID,
        Conference = conference,
        `All-Star` = all_star,
        `Hall of Fame` = hall_of_fame,
        GP = GP,
        MPG = round(minutes_per_game, 1),
        PPG = round(points_per_game, 1),
        RPG = round(rebounds_per_game, 1),
        APG = round(assists_per_game, 1),
        Efficiency = round(simple_efficiency, 2),
        `True Shooting` = round(true_shooting, 3),
        `Team Point Share` = round(team_point_share, 3)
      ) %>%
      head(25)
  }, striped = TRUE, bordered = TRUE, spacing = "s")

  output$efficiency_plot <- renderPlot({
    data <- filtered_data() %>%
      filter(!is.na(points_per_game), !is.na(tpvi))

    req(nrow(data) > 0)

    ggplot(data, aes(x = points_per_game, y = tpvi, color = all_star)) +
      geom_point(alpha = 0.65, size = 2) +
      geom_point(
        data = data %>% filter(player_name == input$player),
        color = "#111111",
        fill = "#ffcc33",
        shape = 21,
        size = 4,
        stroke = 1.2
      ) +
      labs(
        x = "Points per game",
        y = "TPVI",
        color = "Selection",
        caption = "TPVI reflects scoring, efficiency, playmaking, possession, role and availability."
      ) +
      theme_minimal(base_size = 13)
  })

  output$all_star_plot <- renderPlot({
    data <- filtered_data() %>%
      filter(!is.na(tpvi))

    req(nrow(data) > 0)

    ggplot(data, aes(x = all_star, y = tpvi, fill = all_star)) +
      geom_boxplot(alpha = 0.75, outlier.alpha = 0.25) +
      labs(
        x = NULL,
        y = "TPVI",
        fill = "Selection"
      ) +
      theme_minimal(base_size = 13) +
      theme(legend.position = "none")
  })

  output$hall_of_fame_plot <- renderPlot({
    data <- filtered_data() %>%
      filter(!is.na(tpvi))

    req(nrow(data) > 0)

    ggplot(data, aes(x = hall_of_fame, y = tpvi, fill = hall_of_fame)) +
      geom_boxplot(alpha = 0.75, outlier.alpha = 0.25) +
      labs(
        x = NULL,
        y = "TPVI",
        fill = "Hall of Fame"
      ) +
      theme_minimal(base_size = 13) +
      theme(legend.position = "none")
  })

  output$top_efficiency_seasons_plot <- renderPlot({
    data <- filtered_data()
    req(nrow(data) > 0)
    validate(need(any(is.finite(data$tpvi)), "TPVI requires 20 games and 10 minutes per game from 1951–52 onward."))
    plot_top_efficiency_seasons(data, isTRUE(input$best_only))
  })

  output$efficiency_by_era_plot <- renderPlot({
    data <- filtered_data()
    req(nrow(data) > 0)
    plot_efficiency_by_era(data)
  })

  output$all_star_clusters_plot <- renderPlot({
    data <- filtered_data()
    req(nrow(data) > 2)
    plot_all_star_clusters(data)
  })

  output$team_production_share_plot <- renderPlot({
    data <- filtered_data()
    req(nrow(data) > 0)
    plot_team_production_share(data)
  })

  output$similar_player_map_plot <- renderPlot({
    data <- filtered_data()
    req(nrow(data) > 2, input$player)
    plot_similar_player_map(data, input$player)
  })

  output$model_summary <- renderTable({
    data.frame(
      Model = c("Logistic regression", "Random forest"),
      Status = c(
        "Trained on 70% of eligible player seasons; evaluated on 30%",
        ifelse(
          random_forest_available,
          "Trained on the same split with 300 trees",
          "Install randomForest by running source('requirements.R')"
        )
      ),
      `Test Rows` = c(nrow(test_predictions), nrow(test_predictions)),
      check.names = FALSE
    )
  }, bordered = TRUE, spacing = "s")

  output$logistic_confusion <- renderTable({
    table(
      Actual = test_predictions$actual_outcome,
      Predicted = test_predictions$logistic_prediction
    )
  }, bordered = TRUE, spacing = "s")

  output$random_forest_confusion <- renderTable({
    if (!random_forest_available) {
      return(data.frame(Message = "Run source('requirements.R') to install randomForest."))
    }

    table(
      Actual = test_predictions$actual_outcome,
      Predicted = test_predictions$random_forest_prediction
    )
  }, bordered = TRUE, spacing = "s")

  output$should_have_been_all_stars <- renderTable({
    test_predictions %>%
      filter(all_star == "Not All-Star") %>%
      arrange(desc(logistic_probability)) %>%
      transmute(
        Season = year,
        Player = player_name,
        Team = tmID,
        GP = GP,
        PPG = round(points_per_game, 1),
        RPG = round(rebounds_per_game, 1),
        APG = round(assists_per_game, 1),
        `Legacy model score` = round(tall_data_efficiency_score, 1),
        `Logistic All-Star Probability` = round(logistic_probability, 3),
        `Random Forest Probability` = ifelse(
          is.na(random_forest_probability),
          NA,
          round(random_forest_probability, 3)
        )
      ) %>%
      head(20)
  }, striped = TRUE, bordered = TRUE, spacing = "s")

  output$top_prediction_misses <- renderTable({
    test_predictions %>%
      mutate(
        miss_type = case_when(
          all_star_flag & logistic_probability < 0.5 ~ "Actual All-Star ranked too low",
          !all_star_flag & logistic_probability >= 0.5 ~ "Non-All-Star ranked high",
          TRUE ~ "Correct side of threshold"
        )
      ) %>%
      filter(miss_type != "Correct side of threshold") %>%
      mutate(miss_gap = abs(logistic_probability - 0.5)) %>%
      arrange(desc(miss_gap)) %>%
      transmute(
        Season = year,
        Player = player_name,
        Team = tmID,
        Actual = all_star,
        Miss = miss_type,
        PPG = round(points_per_game, 1),
        `Legacy model score` = round(tall_data_efficiency_score, 1),
        `Logistic Probability` = round(logistic_probability, 3)
      ) %>%
      head(20)
  }, striped = TRUE, bordered = TRUE, spacing = "s")

  selected_player_data <- reactive({
    req(input$player)

    player_seasons %>%
      filter(player_name == input$player) %>%
      arrange(year)
  })

  output$player_heading <- renderText({
    req(input$player)
    input$player
  })

  output$player_summary <- renderTable({
    selected_player_data() %>%
      summarise(
        Seasons = n_distinct(year),
        Teams = n_distinct(unlist(strsplit(tmID, "/", fixed = TRUE))),
        `Career GP` = sum(GP, na.rm = TRUE),
        `Career Points` = sum(points, na.rm = TRUE),
        `Best PPG` = round(max(points_per_game, na.rm = TRUE), 1),
        `Best TPVI` = if (any(is.finite(tpvi))) round(max(tpvi, na.rm = TRUE), 1) else NA_real_,
        `Best Efficiency` = round(max(simple_efficiency, na.rm = TRUE), 2),
        `Known All-Star games` = if (all(all_star == "Unknown")) NA_integer_ else sum(all_star == "All-Star"),
        `Hall of Fame` = ifelse(any(hall_of_fame == "Hall of Fame"), "Hall of Fame", "Unverified")
      )
  }, bordered = TRUE, spacing = "s")

  output$tpvi_detail <- renderTable({
    rows <- filter(selected_player_data(), is.finite(tpvi))
    validate(need(nrow(rows), "No qualifying TPVI seasons."))
    fields <- names(tpvi_weights)
    labels <- sprintf("%s %.1f%%", c("Scoring", "Efficiency", "Playmaking",
      "Possession", "Role", "Availability"), 100 * tpvi_weights)
    cbind(data.frame(Season = rows$year, TPVI = round(rows$tpvi, 1)),
          setNames(round(rows[fields], 1), labels))
  }, digits = 1, striped = TRUE)

  output$player_trend <- renderPlot({
    data <- selected_player_data() %>%
      filter(!is.na(tpvi))

    req(nrow(data) > 0)

    ggplot(data, aes(x = year, y = tpvi)) +
      geom_line(color = "#1f77b4", linewidth = 1) +
      geom_point(aes(size = points_per_game, fill = all_star), shape = 21, color = "#111111") +
      labs(
        x = "Season",
        y = "TPVI",
        size = "PPG",
        fill = "Selection"
      ) +
      theme_minimal(base_size = 13)
  })
}

shinyApp(ui, server)
