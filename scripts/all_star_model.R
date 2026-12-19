library(dplyr)
source("R/seasons.R")
output_dir <- "outputs"
dir.create(output_dir, showWarnings = FALSE)
player_seasons <- build_seasons("data/Stats_Extended_Before_2013")
model_data <- model_rows(player_seasons)

set.seed(42)
train_rows <- sample(seq_len(nrow(model_data)), size = floor(0.7 * nrow(model_data)))
train_data <- model_data[train_rows, ]
test_data <- model_data[-train_rows, ]

logistic_model <- glm(
  all_star_flag ~ tall_data_efficiency_score + points_per_game + rebounds_per_game +
    assists_per_game + turnovers_per_game + field_goal_attempts_per_game +
    minutes_per_game + team_production_share + true_shooting,
  data = train_data,
  family = binomial()
)

predictions <- test_data %>%
  mutate(
    logistic_probability = predict(logistic_model, newdata = test_data, type = "response"),
    logistic_prediction = logistic_probability >= 0.5
  )

logistic_confusion <- as.data.frame(
  table(
    Actual = predictions$all_star_flag,
    Predicted = predictions$logistic_prediction
  )
)

write.csv(logistic_confusion, file.path(output_dir, "logistic_confusion_matrix.csv"), row.names = FALSE)

if (requireNamespace("randomForest", quietly = TRUE)) {
  random_forest_model <- randomForest::randomForest(
    as.factor(all_star_flag) ~ tall_data_efficiency_score + points_per_game + rebounds_per_game +
      assists_per_game + turnovers_per_game + field_goal_attempts_per_game +
      minutes_per_game + team_production_share + true_shooting,
    data = train_data,
    ntree = 300
  )

  predictions$random_forest_probability <- predict(
    random_forest_model,
    newdata = test_data,
    type = "prob"
  )[, "TRUE"]
  predictions$random_forest_prediction <- predictions$random_forest_probability >= 0.5

  random_forest_confusion <- as.data.frame(
    table(
      Actual = predictions$all_star_flag,
      Predicted = predictions$random_forest_prediction
    )
  )

  write.csv(
    random_forest_confusion,
    file.path(output_dir, "random_forest_confusion_matrix.csv"),
    row.names = FALSE
  )
} else {
  predictions$random_forest_probability <- NA_real_
  predictions$random_forest_prediction <- NA
}

should_have_been_all_stars <- predictions %>%
  filter(!all_star_flag) %>%
  arrange(desc(logistic_probability)) %>%
  transmute(
    year,
    player_name,
    tmID,
    GP,
    points_per_game,
    rebounds_per_game,
    assists_per_game,
    tall_data_efficiency_score,
    logistic_probability,
    random_forest_probability
  ) %>%
  head(50)

top_prediction_misses <- predictions %>%
  mutate(
    miss_type = case_when(
      all_star_flag & logistic_probability < 0.5 ~ "Actual All-Star ranked too low",
      !all_star_flag & logistic_probability >= 0.5 ~ "Non-All-Star ranked high",
      TRUE ~ "Correct side of threshold"
    ),
    miss_gap = abs(logistic_probability - 0.5)
  ) %>%
  filter(miss_type != "Correct side of threshold") %>%
  arrange(desc(miss_gap)) %>%
  transmute(
    year,
    player_name,
    tmID,
    all_star,
    miss_type,
    points_per_game,
    tall_data_efficiency_score,
    logistic_probability
  ) %>%
  head(50)

write.csv(
  should_have_been_all_stars,
  file.path(output_dir, "should_have_been_all_stars.csv"),
  row.names = FALSE
)

write.csv(
  top_prediction_misses,
  file.path(output_dir, "top_prediction_misses.csv"),
  row.names = FALSE
)

message("Wrote All-Star model outputs to ", normalizePath(output_dir))
