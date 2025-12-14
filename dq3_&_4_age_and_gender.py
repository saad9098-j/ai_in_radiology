from ftplib import print_line

import pandas as pd

raw_data_folder = "ai_in_radiology"
study_df = pd.read_parquet(raw_data_folder+"/dataset_study.parquet")
print(study_df, "\n")

patients_df = pd.read_parquet(raw_data_folder+"/dataset_patients_cleaned.parquet")

# Check if each patient_id is unique for 1:n relationship (avoid n:m)
print("Are patient_ids unique? ", str(patients_df["patient_id"].is_unique), "\n")

df_all = study_df.merge(patients_df, how="outer", on="patient_id") # Join with nulls in columns of other df if there is no patient_id match
df_cleaned = df_all[["patient_id", "age", "treatment", "pathology", "alg_pred", "gt_average_all"]].drop_duplicates()
print(df_cleaned)
print(df_cleaned.describe(), "\n")
print(df_cleaned.info(), "\n")