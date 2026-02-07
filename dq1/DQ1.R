library(tidyverse)
library(pROC)

study_df <- read_parquet(file.choose())

roc_ai_only <- study_df |>
  filter(condition == "ai_only") |>
  roc(
    response  = gt_binary_simple_all,
    predictor = pred,
    quiet = TRUE
  )



roc_rad_only <- study_df |>
  filter(condition == "reader_only") |>
  roc(
    response  = gt_binary_simple_all,
    predictor = pred,
    quiet = TRUE
  )

roc_rad_ch <- study_df |>
  filter(condition == "reader_ch") |>
  roc(
    response  = gt_binary_simple_all,
    predictor = pred,
    quiet = TRUE
  )

ai_acc <- auc(roc_ai_only)
rad_acc <- auc(roc_rad_only)
rad_ch_acc <- auc(roc_rad_ch)
ai_acc
rad_acc
rad_ch_acc
