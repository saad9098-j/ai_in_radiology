# conda activate pr-pr-python-r
# conda install -c conda-forge pyarrow
# conda install -c conda-forge sklearn
# alternatively: python -m pip install pyarrow

from pathlib import Path
import pandas as pd
from sklearn.metrics import roc_auc_score

REPO_ROOT = Path(__file__).resolve().parents[1]   # ai-in-medicine-tu-python-r
raw_data_folder = REPO_ROOT / "ai_in_radiology"

# require python -m pip install pyarrow
study_df = pd.read_parquet(raw_data_folder / "pivoted_dataset_study.parquet")
patients_df = pd.read_parquet(raw_data_folder / "dataset_patients_cleaned.parquet")

# Check if each patient_id is unique for 1:n relationship (avoid n:m)
print("Are patient_ids unique? ", str(patients_df["patient_id"].is_unique), "\n")

df_all = study_df.merge(patients_df, how="outer", on="patient_id") # Join with nulls in columns of other df if there is no patient_id match
df_cleaned = df_all[["age_group",  "condition", "gt_binary_simple_all", "pred"]].drop_duplicates().dropna()
print(df_cleaned)

def auroc_safe(y_true, y_pred):
    if y_true.nunique() < 2: # checks if both classes of gt (0 and 1) are present
        return float("nan")
    return roc_auc_score(y_true, y_pred)

# calculate AUROC over pred vs. gt_binary_simple_all for groups of age_group + condition
df_final = (df_cleaned.groupby(["condition", "age_group"], observed=False)[["pred","gt_binary_simple_all"]]
            .apply(lambda g: auroc_safe(g["gt_binary_simple_all"], g["pred"])).reset_index(name="auroc"))

with pd.option_context(
    'display.max_rows', None,
    'display.max_columns', None,
    'display.width', None,
    'display.max_colwidth', None
):
    print(df_final)
