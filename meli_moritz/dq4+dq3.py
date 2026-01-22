# conda activate pr-pr-python-r
# conda install -c conda-forge pyarrow
# conda install -c conda-forge sklearn
# alternatively: python -m pip install pyarrow
# import matplotlib.pyplot as plt


from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
import matplotlib.pyplot as plt


REPO_ROOT = Path(__file__).resolve().parents[1]   # ai-in-medicine-tu-python-r
raw_data_folder = REPO_ROOT / "ai_in_radiology"

# require python -m pip install pyarrow
study_df = pd.read_parquet(raw_data_folder / "df_final.parquet")

# make sure with_ai exists and is boolean-ish
study_df["with_ai"] = study_df["with_ai"].fillna(False).astype(bool)

# new 3-level diagnostic method (ignores clinical history)
# base = rad_only / rad_ai depending on with_ai
study_df["diagnostic_method_wo_ch"] = study_df["with_ai"].map({True: "rad_ai", False: "rad_only"})

# override to "ai" where diagnostic_method is ai
is_ai = study_df["diagnostic_method"].astype(str).eq("ai")
study_df.loc[is_ai, "diagnostic_method_wo_ch"] = "ai"

patients_df = pd.read_parquet(raw_data_folder / "df_patients_grouped.parquet")

# Check if each patient_id is unique for 1:n relationship (avoid n:m)
print("Are patient_ids unique? ", str(patients_df["patient_id"].is_unique), "\n")

df_all = study_df.merge(patients_df, how="outer", on="patient_id") # Join with nulls in columns of other df if there is no patient_id match
df_cleaned = df_all[["age_group",  "diagnostic_method_wo_ch", "binary_ground_truth", "prediction"]].drop_duplicates().dropna()

def auroc_safe(y_true, y_prediction):
    if y_true.nunique() < 2: # checks if both classes of gt (0 and 1) are present
        return float("nan")
    return roc_auc_score(y_true, y_prediction)

# calculate AUROC over prediction vs. binary_ground_truth for groups of age_group + condition
df_final = (df_cleaned.groupby(["diagnostic_method_wo_ch", "age_group"], observed=False)[["prediction","binary_ground_truth"]]
            .apply(lambda g: auroc_safe(g["binary_ground_truth"], g["prediction"])).reset_index(name="auroc"))

with pd.option_context(
    'display.max_rows', None,
    'display.max_columns', None,
    'display.width', None,
    'display.max_colwidth', None
):
    print(df_final)
# import matplotlib.pyplot as plt

# ================================
# Shared config (use in both plots)
# ================================
hue_order = ["ai", "rad_ai", "rad_only"]

method_color = {
    "ai": "#1f77b4", # blue
    "rad_ai": "#2ca02c", # green in between
    "rad_only": "#f1c40f", # yellow
    "rad_ch": "#ff7f0e", # orange
    "rad_ch_ai": "#e377c2" # magenta
}

def apply_y_grid(ax):
    ax.set_ylim(0.5, 1.0)
    ax.set_yticks(np.arange(0.5, 1.01, 0.1))
    ax.grid(axis="y", which="major", color="0.8", linewidth=0.6)

# ================================
# DQ4: AUROC by ten-year age groups across diagnostic methods
# ================================

# ---------
# 1) Sort order for age groups (so x-axis is in the right order)
# ---------
age_order = ["0-19","20-29","30-39","40-49","50-59","60-69","70-79","80-89","90-99","100+"]

# Ensure age_group is treated as an ordered categorical variable
df_final["age_group"] = pd.Categorical(df_final["age_group"], categories=age_order, ordered=True)

# Sort rows for clean plotting
df_final = df_final.dropna(subset=["age_group"]).sort_values(["diagnostic_method_wo_ch", "age_group"])

# 2) Plot
fig, ax = plt.subplots(figsize=(10, 5))

for method in hue_order:
    subset = df_final[df_final["diagnostic_method_wo_ch"] == method]
    if subset.empty:
        raise ValueError(
            f"Expected method '{method}' is missing in df_final. "
            f"Available methods: {sorted(df_final['diagnostic_method_wo_ch'].dropna().unique())}"
        )

    ax.plot(
        subset["age_group"].astype(str),
        subset["auroc"],
        marker="o",
        label=method,
        color=method_color[method]
    )

# 3) Style
apply_y_grid(ax)

ax.set_xlabel("Age")
ax.set_ylabel("Accuracy (AUROC)")
ax.set_title("Accuracy in age groups across diagnostic methods")
ax.tick_params(axis="x", rotation=45)
ax.legend(title="Diagnostic method") #, bbox_to_anchor=(1.02, 1), loc="upper left")

plt.tight_layout()
plt.show()

# ================================
# DQ3: AUROC by gender across diagnostic methods
# ================================

# 1) Gender-Spalte finden
possible_gender_cols = ["gender", "sex", "patient_gender", "patient_sex", "sex_cleaned", "gender_cleaned"]
gender_col = next((c for c in possible_gender_cols if c in df_all.columns), None)

if gender_col is None:
    raise ValueError("No gender/sex column found. Please set gender_col manually.")

print(f"Using gender column: {gender_col}")

# 2) Neues Cleaning nur für Gender
df_gender = (
    df_all[[gender_col, "diagnostic_method_wo_ch", "binary_ground_truth", "prediction"]]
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
    df_gender.groupby(["diagnostic_method_wo_ch", "gender_group"], observed=False)[["prediction", "binary_ground_truth"]]
    .apply(lambda g: auroc_safe(g["binary_ground_truth"], g["prediction"]))
    .reset_index(name="auroc")
)

# 4) Plot
plot_df = (df_gender_auroc
           .pivot_table(index="gender_group",
                        columns="diagnostic_method_wo_ch",
                        values="auroc",
                        aggfunc="mean")
           .reindex(columns=hue_order))

bar_colors = [method_color[m] for m in hue_order]

ax = plot_df.plot(kind="bar", color=bar_colors, rot=0)

ax.set_axisbelow(True)  # grid behind bars/lines
apply_y_grid(ax)

ax.set_title("Accuracy in gender groups across diagnostic methods")
ax.set_xlabel("Gender")
ax.set_ylabel("Accuracy (AUROC)")
ax.legend(title="Diagnostic method")

plt.tight_layout()
plt.show()


