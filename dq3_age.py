import pandas as pd
import ai_in_radiology.dataset_study_parser as parser

filename = parser.writeDatasetCSV(1000, 'dataset_study_dq3')
df = pd.read_csv(filename, delimiter=";")  # df can be used for analyzing the file properties, e.g. select specific columns
df = df.sort_values(by = 'patient_id')
df = df[["patient_id", "pathology", "treatment", "alg_pred", "gt_average_all"]]
df = df.info()
# df = df.groupby("patient_id").nunique()

print(df)