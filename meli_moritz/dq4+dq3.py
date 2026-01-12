# conda activate pr-pr-python-r
# conda install -c conda-forge pyarrow
# conda install -c conda-forge sklearn
# alternatively: python -m pip install pyarrow
# import matplotlib.pyplot as plt


from pathlib import Path
import pandas as pd
from sklearn.metrics import roc_auc_score
import matplotlib.pyplot as plt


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
# import matplotlib.pyplot as plt

# ---------
# 1) Sort order for age groups (so x-axis is in the right order)
# ---------
age_order = ["0-19","20-29","30-39","40-49","50-59","60-69","70-79","80-89","90-99","100+"]

# Ensure age_group is treated as an ordered categorical variable
df_final["age_group"] = pd.Categorical(df_final["age_group"], categories=age_order, ordered=True)

# Sort rows for clean plotting
df_final = df_final.sort_values(["condition", "age_group"])
df_final = df_final.dropna(subset=["age_group"])


# ---------
# 2) Create line plot: one line per condition across age groups
# ---------
plt.figure(figsize=(10, 5))

for condition in df_final["condition"].unique():
    subset = df_final[df_final["condition"] == condition]
    plt.plot(subset["age_group"].astype(str), subset["auroc"], marker="o", label=condition)

# ---------
# 3) Labels, title, legend
# ---------
plt.xlabel("Age group")
plt.ylabel("AUROC")
plt.title("AUROC by age group across conditions (methods)")
plt.xticks(rotation=45)
plt.ylim(0.5, 1.0)  # optional: fixes scale so comparisons are easier
plt.legend(title="Condition", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()

# Show plot
plt.show()

# AUROC x gender DQ3
# ================================
# DQ: AUROC by gender across conditions (methods)
# ================================

# 1) Gender-Spalte finden
possible_gender_cols = ["gender", "sex", "patient_gender", "patient_sex", "sex_cleaned", "gender_cleaned"]
gender_col = next((c for c in possible_gender_cols if c in df_all.columns), None)

if gender_col is None:
    raise ValueError("No gender/sex column found. Please set gender_col manually.")

print(f"Using gender column: {gender_col}")

# 2) Neues Cleaning nur für Gender
df_gender = (
    df_all[[gender_col, "condition", "gt_binary_simple_all", "pred"]]
    .drop_duplicates()
    .dropna()
    .copy()
)

def normalize_gender(x):
    s = str(x).strip().lower()
    mapping = {
        "m": "male", "male": "male", "1": "male",
        "f": "female", "female": "female", "0": "female",
        "other": "other", "diverse": "other",
        "unknown": "unknown"
    }
    return mapping.get(s, s)

df_gender["gender_group"] = df_gender[gender_col].apply(normalize_gender)

# 3) AUROC pro condition × gender
df_gender_auroc = (
    df_gender.groupby(["condition", "gender_group"], observed=False)[["pred", "gt_binary_simple_all"]]
    .apply(lambda g: auroc_safe(g["gt_binary_simple_all"], g["pred"]))
    .reset_index(name="auroc")
)

# 4) Plot
plt.figure(figsize=(10,5))

for g in df_gender_auroc["gender_group"].unique():
    subset = df_gender_auroc[df_gender_auroc["gender_group"] == g]
    plt.plot(subset["condition"], subset["auroc"], marker="o", label=g)

plt.xlabel("Condition")
plt.ylabel("AUROC")
plt.title("AUROC by gender across conditions")
plt.xticks(rotation=25)
plt.ylim(0.5, 1.0)
plt.legend(title="Gender")
plt.tight_layout()
plt.show()




