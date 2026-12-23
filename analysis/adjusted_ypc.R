#!/usr/bin/env Rscript

# Context-adjusted rushing analysis for Bhayshul Tuten.
# E(model) is the mean predicted yards across his carries, conditional on
# pre-snap context and the offense's lagged, shrunk team YBC/A.

suppressPackageStartupMessages({
  library(data.table)
  library(nflreadr)
  library(xgboost)
})
set.seed(20260926)

target_player <- "Tuten"
target_season <- 2026L
target_weeks <- 1:2
train_seasons <- 2022:2025
history_start <- 2018L
lookback_games <- 8L
game_decay <- 0.80
season_decay <- 0.50
prior_attempts <- 60

message("Loading play-by-play, FTN box counts, player positions, and PFR rushing data...")
pbp <- as.data.table(load_pbp(seasons = c(train_seasons, target_season)))
ftn <- as.data.table(load_ftn_charting(seasons = c(train_seasons, target_season)))
players <- as.data.table(load_players())
pfr <- as.data.table(load_pfr_advstats(
  seasons = history_start:target_season,
  stat_type = "rush",
  summary_level = "week"
))
weekly_stats <- as.data.table(load_player_stats(
  seasons = target_season,
  summary_level = "week"
))

# Aggregate PFR's player-week YBC and carries to team-game totals. Calculate
# each game's pregame blocking proxy using only prior team games. The latest
# eight games receive exponential recency weights; prior-season games are
# further discounted. A 60-attempt league prior keeps small samples stable.
pfr[, `:=`(
  season = as.integer(season),
  week = as.integer(week),
  carries = as.numeric(carries),
  ybc = as.numeric(rushing_yards_before_contact)
)]
team_games <- pfr[week <= 18 & !is.na(team), .(
  game_carries = sum(carries, na.rm = TRUE),
  game_ybc = sum(ybc, na.rm = TRUE)
), by = .(season, week, team)]
team_games <- team_games[game_carries > 0 & is.finite(game_ybc)]
setorder(team_games, season, week, team)

team_games[, prior_team_ybc_a := NA_real_]
for (i in seq_len(nrow(team_games))) {
  row <- team_games[i]
  prior_league <- team_games[season < row$season]
  league_ybc_a <- if (nrow(prior_league) > 0 && sum(prior_league$game_carries) > 0) {
    sum(prior_league$game_ybc) / sum(prior_league$game_carries)
  } else {
    # The history feed starts in 2018; this neutral fallback is used only if
    # that starting season has no earlier team-game data.
    mean(team_games$game_ybc / team_games$game_carries, na.rm = TRUE)
  }
  prior <- team_games[team == row$team &
    (season < row$season | (season == row$season & week < row$week))]
  if (nrow(prior) > 0) {
    prior <- tail(prior, lookback_games)
    age <- rev(seq_len(nrow(prior)) - 1L)
    weights <- game_decay^age * season_decay^(row$season - prior$season)
    weighted_att <- sum(prior$game_carries * weights)
    weighted_ybc <- sum(prior$game_ybc * weights)
  } else {
    weighted_att <- 0
    weighted_ybc <- 0
  }
  team_games[i, prior_team_ybc_a :=
    (weighted_ybc + prior_attempts * league_ybc_a) /
      (weighted_att + prior_attempts)]
}

# FTN has a per-play box count from 2022 onward and is available early in the
# season; participation personnel packages are not required for this model.
box <- ftn[, .(
  game_id = as.character(nflverse_game_id),
  play_id = as.integer(nflverse_play_id),
  n_defense_box = as.numeric(n_defense_box)
)]
setkey(box, game_id, play_id)

pbp[, `:=`(
  season = as.integer(season),
  week = as.integer(week),
  play_id = as.integer(play_id),
  game_id = as.character(game_id),
  rusher_player_id = as.character(rusher_player_id),
  team = as.character(posteam)
)]
rb_ids <- unique(players[position == "RB" & !is.na(gsis_id), as.character(gsis_id)])
carries <- pbp[season >= min(train_seasons) & season <= target_season &
  play_type == "run" & !is.na(rusher_player_id) &
  rusher_player_id %chin% rb_ids & !is.na(rushing_yards) &
  !is.na(down) & !is.na(ydstogo) & !is.na(yardline_100)]
carries <- box[carries, on = .(game_id, play_id)]
carries <- team_games[carries, on = .(season, week, team)]

# Use the feature set available for both historical training and 2026 target
# carries. The target is official rusher yards on the play, not team net yards.
carries[, `:=`(
  yards = as.numeric(rushing_yards),
  rush_td = as.integer(rush_touchdown == 1),
  down = factor(as.integer(down), levels = 1:4),
  ydstogo = as.numeric(ydstogo),
  yardline_100 = as.numeric(yardline_100),
  n_defense_box = as.numeric(n_defense_box),
  prior_team_ybc_a = as.numeric(prior_team_ybc_a),
  shotgun = factor(ifelse(shotgun == 1, "shotgun", "under_center")),
  run_location = factor(run_location),
  run_gap = factor(run_gap)
)]
carries <- carries[is.finite(n_defense_box) & is.finite(prior_team_ybc_a)]

# One common design matrix fixes factor levels across training, validation,
# and target data. Missing run direction/gap is preserved as an explicit level.
for (col in c("run_location", "run_gap")) {
  carries[is.na(get(col)), (col) := "unknown"]
}
carries[, `:=`(run_location = factor(run_location), run_gap = factor(run_gap))]
design <- model.matrix(
  ~ down + ydstogo + yardline_100 + n_defense_box + prior_team_ybc_a +
    shotgun + run_location + run_gap,
  data = carries
)[, -1, drop = FALSE]

train_idx <- which(carries$season %in% 2022:2024)
valid_idx <- which(carries$season == 2025)
target_idx <- which(carries$season == target_season & carries$week %in% target_weeks &
  grepl(target_player, carries$rusher_player_name, ignore.case = TRUE))
if (!length(train_idx) || !length(valid_idx)) stop("Historical train/validation rows are missing.")
if (!length(target_idx)) stop("No target-player carries found for requested weeks.")

params <- list(
  objective = "reg:squarederror",
  eval_metric = "rmse",
  eta = 0.03,
  max_depth = 3L,
  min_child_weight = 25,
  subsample = 0.85,
  colsample_bytree = 0.90,
  lambda = 10,
  nthread = 1L
)
dtrain <- xgb.DMatrix(data = design[train_idx, , drop = FALSE], label = carries$yards[train_idx])
dvalid <- xgb.DMatrix(data = design[valid_idx, , drop = FALSE], label = carries$yards[valid_idx])
validation_model <- xgb.train(
  params = params, data = dtrain, nrounds = 1200L,
  watchlist = list(train = dtrain, validation = dvalid),
  early_stopping_rounds = 60L, verbose = 0
)
best_rounds <- validation_model$best_iteration
if (is.null(best_rounds) || best_rounds < 1) best_rounds <- 300L

fit_idx <- which(carries$season %in% train_seasons)
dfit <- xgb.DMatrix(data = design[fit_idx, , drop = FALSE], label = carries$yards[fit_idx])
final_model <- xgb.train(params = params, data = dfit, nrounds = best_rounds, verbose = 0)
valid_pred <- predict(final_model, xgb.DMatrix(design[valid_idx, , drop = FALSE]))
baseline <- mean(carries$yards[fit_idx], na.rm = TRUE)
rmse <- function(x, y) sqrt(mean((x - y)^2))
mae <- function(x, y) mean(abs(x - y))

target <- copy(carries[target_idx])
target[, expected_yards := predict(final_model, xgb.DMatrix(design[target_idx, , drop = FALSE]))]
summary <- target[, .(
  carries = .N,
  actual_yards = sum(yards),
  actual_ypc = mean(yards),
  expected_yards = sum(expected_yards),
  e_model = mean(expected_yards),
  ypc_over_expected = mean(yards - expected_yards),
  avg_prior_team_ybc_a = mean(prior_team_ybc_a),
  avg_defenders_in_box = mean(n_defense_box)
), by = .(week)]
setorder(summary, week)

cat("\nOUT-OF-TIME VALIDATION (train 2022-24, validate 2025)\n")
cat(sprintf("Rows: %d | RMSE: %.3f | MAE: %.3f | train-mean RMSE: %.3f\n",
  length(valid_idx), rmse(carries$yards[valid_idx], valid_pred),
  mae(carries$yards[valid_idx], valid_pred),
  rmse(carries$yards[valid_idx], rep(baseline, length(valid_idx)))))
cat(sprintf("Final fit: seasons %d-%d, %d RB carries; rounds=%d\n",
  min(train_seasons), max(train_seasons), length(fit_idx), best_rounds))
cat("\nTUTEN: EXPECTED YPC BY WEEK\n")
print(summary[, .(
  week, carries, actual_yards,
  actual_ypc = round(actual_ypc, 2),
  e_model = round(e_model, 2),
  ypc_over_expected = round(ypc_over_expected, 2),
  prior_team_ybc_a = round(avg_prior_team_ybc_a, 2),
  defenders_in_box = round(avg_defenders_in_box, 2)
)])
cat("\nCOMBINED WEEKS 1-2\n")
cat(sprintf("Carries: %d | Actual YPC: %.2f | E(model): %.2f | YPC over expected: %+.2f\n",
  nrow(target), mean(target$yards), mean(target$expected_yards),
  mean(target$yards - target$expected_yards)))
cat(sprintf("Model target carry rows joined to FTN box count: %d / %d\n",
  nrow(carries[season == target_season & week %in% target_weeks &
    grepl(target_player, rusher_player_name, ignore.case = TRUE)]),
  nrow(pbp[season == target_season & week %in% target_weeks &
    play_type == "run" & grepl(target_player, rusher_player_name, ignore.case = TRUE)])))

# Expected rushing TDs: fit an unweighted probability model so its outputs can
# be summed as expected events. Unweighted log-loss avoids the distorted base
# rate produced by class-balancing weights.
td_train <- xgb.DMatrix(
  data = design[train_idx, , drop = FALSE],
  label = carries$rush_td[train_idx]
)
td_valid <- xgb.DMatrix(
  data = design[valid_idx, , drop = FALSE],
  label = carries$rush_td[valid_idx]
)
td_params <- modifyList(params, list(
  objective = "binary:logistic",
  eval_metric = "logloss",
  max_depth = 2L,
  min_child_weight = 35
))
td_validation_model <- xgb.train(
  params = td_params, data = td_train, nrounds = 1200L,
  watchlist = list(train = td_train, validation = td_valid),
  early_stopping_rounds = 60L, verbose = 0
)
td_rounds <- td_validation_model$best_iteration
if (is.null(td_rounds) || td_rounds < 1) td_rounds <- 300L
td_valid_prob <- predict(td_validation_model, td_valid)
td_base_rate <- mean(carries$rush_td[train_idx])
brier <- function(y, p) mean((y - p)^2)
log_loss <- function(y, p) {
  p <- pmin(1 - 1e-15, pmax(1e-15, p))
  -mean(y * log(p) + (1 - y) * log(1 - p))
}

td_fit <- xgb.DMatrix(
  data = design[fit_idx, , drop = FALSE],
  label = carries$rush_td[fit_idx]
)
td_model <- xgb.train(params = td_params, data = td_fit, nrounds = td_rounds, verbose = 0)
target[, p_rush_td := predict(td_model, xgb.DMatrix(design[target_idx, , drop = FALSE]))]
td_summary <- target[, .(
  carries = .N,
  actual_rushing_tds = sum(rush_td),
  expected_rushing_tds = sum(p_rush_td),
  td_over_expected = sum(rush_td - p_rush_td),
  mean_td_probability = mean(p_rush_td)
), by = .(week)]
setorder(td_summary, week)

cat("\nRUSHING-TD PROBABILITY VALIDATION (train 2022-24, validate 2025)\n")
cat(sprintf("Training TD rate: %.3f | validation TD rate: %.3f\n",
  td_base_rate, mean(carries$rush_td[valid_idx])))
cat(sprintf("Validation Brier: %.5f | baseline Brier: %.5f | validation log loss: %.5f | baseline log loss: %.5f\n",
  brier(carries$rush_td[valid_idx], td_valid_prob),
  brier(carries$rush_td[valid_idx], rep(td_base_rate, length(valid_idx))),
  log_loss(carries$rush_td[valid_idx], td_valid_prob),
  log_loss(carries$rush_td[valid_idx], rep(td_base_rate, length(valid_idx)))))
cat(sprintf("Final TD model: %d RB carries; rounds=%d\n", length(fit_idx), td_rounds))
cat("\nTUTEN: EXPECTED RUSHING TDS BY WEEK\n")
print(td_summary[, .(
  week, carries, actual_rushing_tds,
  expected_rushing_tds = round(expected_rushing_tds, 3),
  td_over_expected = round(td_over_expected, 3),
  avg_carry_td_probability = round(mean_td_probability, 4)
)])
cat(sprintf("Combined: %d carries | Actual TDs: %d | Expected TDs: %.3f | TDs over expected: %+.3f\n",
  nrow(target), sum(target$rush_td), sum(target$p_rush_td),
  sum(target$rush_td - target$p_rush_td)))

# Build the requested all-RB scatter dataset. Fantasy points are half-PPR:
# nflverse's standard points plus half a point per reception.
current_idx <- which(carries$season == target_season & carries$week %in% target_weeks)
if (!length(current_idx)) stop("No current-season RB carries found for chart.")
current_pred <- predict(final_model, xgb.DMatrix(design[current_idx, , drop = FALSE]))
current <- copy(carries[current_idx])
current[, expected_yards := current_pred]
weekly_stats[, `:=`(
  season = as.integer(season), week = as.integer(week),
  player_id = as.character(player_id),
  fantasy_points = as.numeric(fantasy_points),
  receptions = as.numeric(receptions)
)]
fp <- weekly_stats[season == target_season & week %in% target_weeks & position == "RB",
  .(half_ppr = sum(fantasy_points + 0.5 * receptions, na.rm = TRUE)),
  by = .(player_id)]
setorder(weekly_stats, week)
player_names <- weekly_stats[season == target_season & week %in% target_weeks & position == "RB",
  .(player = last(player_display_name), team = last(team)), by = .(player_id)]
scatter <- current[, .(
  carries = .N,
  actual_ypc = mean(yards),
  e_model = mean(expected_yards),
  ypc_over_expected = mean(yards - expected_yards)
), by = .(player_id = rusher_player_id)]
scatter <- player_names[scatter, on = .(player_id)]
scatter <- fp[scatter, on = .(player_id)]
scatter[is.na(half_ppr), half_ppr := 0]
setorder(scatter, player)
out_path <- Sys.getenv("SCATTER_DATA_PATH", unset = "")
if (nzchar(out_path)) fwrite(scatter, out_path)
if (identical(Sys.getenv("PRINT_SCATTER", "1"), "1")) {
  cat("\nSCATTER DATA (one point per RB; half-PPR; all with >=1 carry)\n")
  cat(jsonlite::toJSON(scatter[, .(
    player, team, carries,
    x = round(ypc_over_expected, 3),
    y = round(half_ppr, 2),
    actual_ypc = round(actual_ypc, 2),
    e_model = round(e_model, 2)
  )], dataframe = "rows", auto_unbox = TRUE, na = "null"), "\n")
} else {
  cat(sprintf("\nScatter rows: %d\n", nrow(scatter)))
}
