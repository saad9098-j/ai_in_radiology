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
import matplotlib.patches as mpatches

# ------
# Preprocessing Step 1: import and clean patient data
# ------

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

def auroc_safe(y_true, y_prediction):
    if y_true.nunique() < 2: # checks if both classes of gt (0 and 1) are present
        return float("nan")
    return roc_auc_score(y_true, y_prediction)

def normalize_gender(x):
    s = str(x).strip().lower()
    mapping = {
        "m": "male", "male": "male", "1": "male",
        "f": "female", "female": "female", "0": "female",
        "other": "other", "diverse": "other",
        "unknown": "unknown"
    }
    return mapping.get(s, s)

# ------
# Preprocessing Step 2: Define shared config (used in all plots)
# ------
hue_order = ["rad_only", "ai", "rad_ai"]

method_color = {
    "ai": "#1f77b4", # blue
    "rad_ai": "#2ca02c", # green in between
    "rad_only": "#f1c40f", # yellow
    "rad_ch": "#ff7f0e", # orange
    "rad_ch_ai": "#e377c2" # magenta
}

def apply_y_grid(ax):
    ax.grid(axis="y", which="major", color="0.8", linewidth=0.6)

def p_to_stars(p):
    if not np.isfinite(p):
        return ""
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return ""

def p_to_label(p):
    if not np.isfinite(p):
        return "p=n/a"
    if p < 0.001:
        return "p<0.001"
    return f"p={p:.3f}"

# ------
# Preprocessing Step 3: join merge study and patient data
# ------
patients_df = pd.read_parquet(raw_data_folder / "df_patients_grouped.parquet")

# Check if each patient_id is unique for 1:n relationship (avoid n:m)
print("Are patient_ids unique? ", str(patients_df["patient_id"].is_unique), "\n")

df_all = study_df.merge(patients_df, how="outer", on="patient_id") # Join with nulls in columns of other df if there is no patient_id match

bar_colors = [method_color[m] for m in hue_order]

# ================================
# DQ4: AUROC by ten-year age groups across diagnostic methods
# ================================

# Sort order for age groups (so x-axis is in the right order)
age_order = ["0-19","20-29","30-39","40-49","50-59","60-69","70-79","80-89","90-99","100+"]

df_filtered = df_all[["age_group",  "diagnostic_method_wo_ch", "binary_ground_truth", "prediction"]].dropna()

# calculate AUROC over prediction vs. binary_ground_truth for groups of age_group + condition
df_final = (df_filtered.groupby(["diagnostic_method_wo_ch", "age_group"], observed=False)[["prediction","binary_ground_truth"]]
            .apply(lambda g: auroc_safe(g["binary_ground_truth"], g["prediction"])).reset_index(name="auroc"))

# Ensure age_group is treated as an ordered categorical variable
df_final["age_group"] = pd.Categorical(df_final["age_group"], categories=age_order, ordered=True)

# Sort rows for clean plotting
df_final_age = df_final.dropna(subset=["age_group"]).sort_values(["diagnostic_method_wo_ch", "age_group"])

# # ------
# # Plot 1: only first diagnostic method for iterative revelation in presentation
# # ------
# fig, ax = plt.subplots(figsize=(10, 5))
#
# for method in hue_order[:1]:
#     subset = df_final_age[df_final_age["diagnostic_method_wo_ch"] == method]
#     if subset.empty:
#         raise ValueError(
#             f"Expected method '{method}' is missing in df_final_age. "
#             f"Available methods: {sorted(df_final_age['diagnostic_method_wo_ch'].dropna().unique())}"
#         )
#
#     ax.plot(
#         subset["age_group"].astype(str),
#         subset["auroc"],
#         marker="o",
#         label=method,
#         color=method_color[method]
#     )
#
# # 3) Style
# apply_y_grid(ax)
# ax.set_ylim(0.5, 1.0)
# ax.set_xlabel("Age")
# ax.set_ylabel("Accuracy (AUROC)")
# ax.set_title("Accuracy in age groups across diagnostic methods")
# ax.tick_params(axis="x", rotation=45)
# ax.legend(title="Diagnostic method", loc="lower left") #, bbox_to_anchor=(1.02, 1))
#
# plt.tight_layout()
# plt.show()
#
# # ------
# # Plot 2: only two diagnostic methods for iterative revelation in presentation
# # ------
# fig, ax = plt.subplots(figsize=(10, 5))
#
# for method in hue_order[:2]:
#     subset = df_final_age[df_final_age["diagnostic_method_wo_ch"] == method]
#     if subset.empty:
#         raise ValueError(
#             f"Expected method '{method}' is missing in df_final_age. "
#             f"Available methods: {sorted(df_final_age['diagnostic_method_wo_ch'].dropna().unique())}"
#         )
#
#     ax.plot(
#         subset["age_group"].astype(str),
#         subset["auroc"],
#         marker="o",
#         label=method,
#         color=method_color[method]
#     )
#
# # 3) Style
# apply_y_grid(ax)
# ax.set_ylim(0.5, 1.0)
# ax.set_xlabel("Age")
# ax.set_ylabel("Accuracy (AUROC)")
# ax.set_title("Accuracy in age groups across diagnostic methods")
# ax.tick_params(axis="x", rotation=45)
# ax.legend(title="Diagnostic method", loc="lower left") #, bbox_to_anchor=(1.02, 1))
#
# plt.tight_layout()
# plt.show()

# ------
# Plot 3
# ------
fig, ax = plt.subplots(figsize=(10, 5))

for method in hue_order:
    subset = df_final_age[df_final_age["diagnostic_method_wo_ch"] == method]
    if subset.empty:
        raise ValueError(
            f"Expected method '{method}' is missing in df_final_age. "
            f"Available methods: {sorted(df_final_age['diagnostic_method_wo_ch'].dropna().unique())}"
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
ax.set_ylim(0.5, 1.0)
ax.set_xlabel("Age")
ax.set_ylabel("Accuracy (AUROC)")
ax.set_title("Accuracy in age groups across diagnostic methods")
ax.tick_params(axis="x", rotation=45)
ax.legend(title="Diagnostic method", loc="lower left") #, bbox_to_anchor=(1.02, 1))

res_dir = REPO_ROOT / "dq4 age" / "results"
res_dir.mkdir(parents=True, exist_ok=True)
figure_name = "age_diagnostic_methods_auroc.png"
res_path = res_dir / figure_name
plt.tight_layout()
plt.savefig(res_path, dpi=300, bbox_inches="tight")
print(f"Saved {figure_name} to: {res_path}")
plt.show()

sd_by_method = (
    df_final_age
    .groupby("diagnostic_method_wo_ch")["auroc"]
    .agg(n_age_groups="count", mean="mean", sd="std")
    .reindex(hue_order)
)

# Max difference (range) across age groups per method
range_by_method = (
    df_final_age
    .groupby("diagnostic_method_wo_ch")["auroc"]
    .agg(
        n_age_groups="count",
        min_auroc="min",
        max_auroc="max",
        max_diff=lambda s: s.max() - s.min()
    )
    .reindex(hue_order)
)

summary = sd_by_method.join(range_by_method[["max_diff"]])
print(summary)