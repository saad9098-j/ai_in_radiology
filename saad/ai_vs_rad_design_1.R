library(tidyverse)

df_study <- read_delim(file.choose())

screenshot_df <- head(select(df_study, uid_clean, patient_id, pathology, design, treatment, probability, alg_pred, gt_average_all), 10)

# without clinical history NIN
# des1_NAI_NIN_df <- filter(df_study, design == 1, treatment == "NIN_NAI")
# des2_NAI_NIN_df <- filter(df_study, design == 2, treatment == "NIN_NAI")
des3_NAI_NIN_df <- filter(df_study, design == 3, treatment == "NIN_NAI")

# with clinical history IN
# des1_NAI_IN_df <- filter(df_study, design == 1, treatment == "IN_NAI")
# des2_NAI_IN_df <- filter(df_study, design == 2, treatment == "IN_NAI")
# des3_NAI_IN_df <- filter(df_study, design == 3, treatment == "IN_NAI")



# without clinical history NIN
# filtered_df <- select(des1_NAI_NIN_df, uid_clean, patient_id, pathology, treatment, probability, alg_pred, gt_average_all)
# filtered_df <- select(des2_NAI_NIN_df, uid_clean, patient_id, pathology, treatment, probability, alg_pred, gt_average_all)
filtered_df <- select(des3_NAI_NIN_df, uid_clean, patient_id, pathology, treatment, probability, alg_pred, gt_average_all)

# with clinical history IN
# filtered_df <- select(des1_NAI_IN_df, uid_clean, patient_id, pathology, treatment, probability, alg_pred, gt_average_all)
# filtered_df <- select(des2_NAI_IN_df, uid_clean, patient_id, pathology, treatment, probability, alg_pred, gt_average_all)
# filtered_df <- select(des3_NAI_IN_df, uid_clean, patient_id, pathology, treatment, probability, alg_pred, gt_average_all)

no_NA_filtered_df <- na.omit(filtered_df)

new_df <- mutate(no_NA_filtered_df, rad_err = abs(gt_average_all - probability), ai_err = abs(gt_average_all - alg_pred))

comparison_scores_long <- new_df %>%
  # Select only the three score variables needed for the plot
  select(probability, alg_pred, gt_average_all) %>%
  
  # Pivot the data longer
  pivot_longer(
    cols = everything(), # Pivot all selected columns
    names_to = "Score_Source",
    values_to = "Probability_Score"
  ) %>%
  
  # Clean up the labels for the legend
  mutate(
    Score_Source = case_when(
      Score_Source == "probability" ~ "Radiologist Probability",
      Score_Source == "alg_pred" ~ "AI Prediction",
      Score_Source == "gt_average_all" ~ "Ground Truth"
    )
  )

# 2. Create the Density Plot with three lines
probability_density_plot <- ggplot(comparison_scores_long, aes(x = Probability_Score, color = Score_Source, fill = Score_Source)) +
  
  # Use geom_density to draw the 'lines' (density curves)
  geom_density(alpha = 0.2, linewidth = 1) +
  
  # Add labels and theme
  labs(
    title = "Distribution of Predicted and Ground Truth Probabilities",
    subtitle = "Assessing where predictions cluster relative to the truth",
    x = "Probability Score (0 to 1)",
    y = "Density",
    color = "Score Source",
    fill = "Score Source"
  ) +
  theme_minimal() +
  # Ensure the x-axis is restricted from 0 to 1 (as they are probabilities)
  coord_cartesian(xlim = c(0, 0.5), ylim = c(0, 50))

# 3. Display the plot
probability_density_plot
