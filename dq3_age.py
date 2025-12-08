import pandas as pd
import ai_in_radiology.dataset_study_to_parquet as parser

# One-time: convert .txt to
# filename = parser.writeDatasetParquet('dataset_study')
# study_df = pd.read_parquet(filename)

# df = df.groupby("patient_id").nunique()

print(study_df)