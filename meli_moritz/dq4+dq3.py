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

# ================================
# DQ1 + 2: diagnostic method comparison AI vs. AI-assistance vs. radiologist-only
# ================================

# 1) Filter relevant fields
study_df_1_2 = study_df[["diagnostic_method_wo_ch", "binary_ground_truth", "prediction"]].dropna().copy()

# 2) AUROC per diagnostic method
study_df_1_2_auroc = (
    study_df_1_2.groupby("diagnostic_method_wo_ch", observed=False)[["prediction", "binary_ground_truth"]]
    .apply(lambda g: auroc_safe(g["binary_ground_truth"], g["prediction"]))
    .reset_index(name="auroc")
)

# ------
# Preprocessing Step 2: Define shared config (used in all plots)
# ------
hue_order = ["ai", "rad_ai", "rad_only"]

method_color = {
    "ai": "#1f77b4", # blue
    "rad_ai": "#2ca02c", # green in between
    "rad_only": "#f1c40f", # yellow
    "rad_ch": "#ff7f0e", # orange
    "rad_ch_ai": "#e377c2" # magenta
}

def apply_y_grid(ax):
    ax.grid(axis="y", which="major", color="0.8", linewidth=0.6)

def autoscale_y(ax, plot_df, pad_frac=0.05, pad_abs=0.01):
    ymin = np.nanmin(plot_df.to_numpy())
    ymax = np.nanmax(plot_df.to_numpy())
    pad = pad_frac * (ymax - ymin) + 0.01 if ymax != ymin else pad_abs
    ax.set_ylim(ymin - pad, ymax + pad)

# ------
# Plot 1
# ------
plot_df = (
    study_df_1_2_auroc
    .set_index("diagnostic_method_wo_ch")
    .reindex(hue_order)
)

ax = plot_df["auroc"].plot(
    kind="bar",
    color=[method_color[m] for m in plot_df.index],  # per-bar colors
    rot=0,
    width=0.85
)
apply_y_grid(ax)
# bar plot does not have auto-scaling
autoscale_y(ax, plot_df)
ax.set_axisbelow(True)
ax.set_title("Accuracy across diagnostic methods", fontsize=12, pad=10)
ax.set_xlabel("Diagnostic method")
ax.set_ylabel("Accuracy (AUROC)")

# nicer spacing for labels
for container in ax.containers:
    ax.bar_label(container, fmt="%.3f", padding=2, fontsize=9)

plt.tight_layout()
plt.show()

# ------
# Preprocessing Step 3: join merge study and patient data
# ------
patients_df = pd.read_parquet(raw_data_folder / "df_patients_grouped.parquet")

# Check if each patient_id is unique for 1:n relationship (avoid n:m)
print("Are patient_ids unique? ", str(patients_df["patient_id"].is_unique), "\n")

df_all = study_df.merge(patients_df, how="outer", on="patient_id") # Join with nulls in columns of other df if there is no patient_id match
df_filtered = df_all[["age_group",  "diagnostic_method_wo_ch", "binary_ground_truth", "prediction"]].dropna()

# calculate AUROC over prediction vs. binary_ground_truth for groups of age_group + condition
df_final = (df_filtered.groupby(["diagnostic_method_wo_ch", "age_group"], observed=False)[["prediction","binary_ground_truth"]]
            .apply(lambda g: auroc_safe(g["binary_ground_truth"], g["prediction"])).reset_index(name="auroc"))

with pd.option_context(
    'display.max_rows', None,
    'display.max_columns', None,
    'display.width', None,
    'display.max_colwidth', None
):
    print(df_final)
# import matplotlib.pyplot as plt
bar_colors = [method_color[m] for m in hue_order]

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

# ------
# 4: Plot 2
# ------
plot_df = (df_gender_auroc
           .pivot_table(index="gender_group",
                        columns="diagnostic_method_wo_ch",
                        values="auroc",
                        aggfunc="mean")
           .reindex(columns=hue_order))

ax = plot_df.plot(kind="bar", color=bar_colors, rot=0, width=0.85)

ax.set_axisbelow(True)  # grid behind bars/lines
apply_y_grid(ax)
# bar plot does not have auto-scaling
autoscale_y(ax, plot_df)
ax.set_title("Accuracy in gender groups across diagnostic methods")
ax.set_xlabel("Gender")
ax.set_ylabel("Accuracy (AUROC)")
ax.legend(title="Diagnostic method", loc="upper left", bbox_to_anchor = (1.02, 1.0))

for container in ax.containers:
    ax.bar_label(container, fmt="%.4f", padding=3)

plt.tight_layout()
plt.show()

# ------
# Plot 3: diagnostic method on x-axis, gender in legend
# ------
plot_df = (
    df_gender_auroc
    .pivot_table(
        index="diagnostic_method_wo_ch",   # x-axis
        columns="gender_group",            # legend
        values="auroc",
        aggfunc="mean"
    )
    .reindex(index=hue_order)              # keep method order
)

ax = plot_df.plot(kind="bar", rot=0, width=0.85, edgecolor="black", linewidth=0.6)
ax.set_axisbelow(True)
apply_y_grid(ax)

# bar plot does not have auto-scaling
autoscale_y(ax, plot_df)
ax.set_title("Accuracy across diagnostic methods by gender")
ax.set_xlabel("Diagnostic method")
ax.set_ylabel("Accuracy (AUROC)")

# no colors but hatches to not confuse with diagnostic methods
hatches = ["///", "oo", "xx", "\\\\", ".."]
methods = list(plot_df.index)

for container, hatch in zip(ax.containers, hatches):
    for j, bar in enumerate(container):
        method = methods[j]
        bar.set_facecolor(method_color[method])
        bar.set_hatch(hatch)

# label ALL bars
for container in ax.containers:
    ax.bar_label(container, fmt="%.4f", padding=3)

# legend with matching patterns
handles = [
    mpatches.Patch(facecolor="white", edgecolor="black", hatch=hatches[i], label=col)
    for i, col in enumerate(plot_df.columns)
]
ax.legend(handles=handles, title="Gender", loc="upper left", bbox_to_anchor=(1.02, 1.0))

# recolor bars by method (x-axis category) + apply hatch by gender
methods = list(plot_df.index)
for container, hatch in zip(ax.containers, hatches):
    for j, bar in enumerate(container): # j = method index along x
        method = methods[j]
        bar.set_facecolor(method_color[method]) # background color = method
        bar.set_hatch(hatch) # pattern = gender

plt.tight_layout()
plt.show()

# ------
# DQ3 Gender: Statistical Significance Test
# ------

from scipy import stats
def bootstrap_auc_comparison(y_true_1, y_pred_1, y_true_2, y_pred_2,
                             n_bootstraps=2000, alpha=0.05):
    """
    Bootstrap confidence interval for difference in AUROCs between two groups
    """
    auc1 = auroc_safe(y_true_1, y_pred_1)
    auc2 = auroc_safe(y_true_2, y_pred_2)

    if np.isnan(auc1) or np.isnan(auc2):
        return {
            'auc1': auc1,
            'auc2': auc2,
            'difference': np.nan,
            'ci_lower': np.nan,
            'ci_upper': np.nan,
            'p_value': np.nan
        }

    observed_diff = auc1 - auc2
    bootstrap_diffs = []

    for i in range(n_bootstraps):
        # Bootstrap sample for group 1
        indices1 = np.random.choice(len(y_true_1), len(y_true_1), replace=True)
        boot_auc1 = auroc_safe(y_true_1.iloc[indices1], y_pred_1.iloc[indices1])

        # Bootstrap sample for group 2
        indices2 = np.random.choice(len(y_true_2), len(y_true_2), replace=True)
        boot_auc2 = auroc_safe(y_true_2.iloc[indices2], y_pred_2.iloc[indices2])

        if not np.isnan(boot_auc1) and not np.isnan(boot_auc2):
            bootstrap_diffs.append(boot_auc1 - boot_auc2)

    if len(bootstrap_diffs) == 0:
        return {
            'auc1': auc1,
            'auc2': auc2,
            'difference': observed_diff,
            'ci_lower': np.nan,
            'ci_upper': np.nan,
            'p_value': np.nan
        }

    # Calculate confidence interval
    ci_lower = np.percentile(bootstrap_diffs, alpha / 2 * 100)
    ci_upper = np.percentile(bootstrap_diffs, (1 - alpha / 2) * 100)

    # P-value: proportion of bootstrap samples where difference has opposite sign
    p_value = np.mean(np.array(bootstrap_diffs) * observed_diff < 0) * 2
    p_value = min(p_value, 1.0)  # Cap at 1.0

    return {
        'auc1': auc1,
        'auc2': auc2,
        'difference': observed_diff,
        'ci_lower': ci_lower,
        'ci_upper': ci_upper,
        'p_value': p_value
    }


# Perform significance tests for each diagnostic method
print("\n" + "=" * 80)
print("STATISTICAL SIGNIFICANCE TESTS: Female vs Male AUROCs")
print("=" * 80)

significance_results = []

for method in hue_order:
    print(f"\n{'─' * 80}")
    print(f"Diagnostic Method: {method.upper()}")
    print(f"{'─' * 80}")

    # Filter data for this diagnostic method
    method_data = df_gender[df_gender["diagnostic_method_wo_ch"] == method].copy()

    # Separate female and male data
    female_data = method_data[method_data["gender_group"] == "female"]
    male_data = method_data[method_data["gender_group"] == "male"]

    if len(female_data) == 0 or len(male_data) == 0:
        print(f"⚠ Insufficient data for {method}")
        continue

    # Extract predictions and ground truth
    y_true_female = female_data["binary_ground_truth"]
    y_pred_female = female_data["prediction"]
    y_true_male = male_data["binary_ground_truth"]
    y_pred_male = male_data["prediction"]

    # Check if both classes are present
    if y_true_female.nunique() < 2 or y_true_male.nunique() < 2:
        print(f"⚠ Insufficient class diversity for {method}")
        continue

    # Perform bootstrap test
    results = bootstrap_auc_comparison(
        y_true_female, y_pred_female,
        y_true_male, y_pred_male,
        n_bootstraps=2000
    )

    # Store results
    significance_results.append({
        'diagnostic_method': method,
        'female_auroc': results['auc1'],
        'male_auroc': results['auc2'],
        'difference': results['difference'],
        'ci_lower': results['ci_lower'],
        'ci_upper': results['ci_upper'],
        'p_value': results['p_value'],
        'n_female': len(female_data),
        'n_male': len(male_data)
    })

    # Print results
    print(f"Female AUROC:     {results['auc1']:.4f} (n={len(female_data)})")
    print(f"Male AUROC:       {results['auc2']:.4f} (n={len(male_data)})")
    print(f"Difference:       {results['difference']:+.4f}")
    print(f"95% CI:           [{results['ci_lower']:.4f}, {results['ci_upper']:.4f}]")
    print(f"P-value:          {results['p_value']:.4f}", end="")

    # Add significance stars
    if results['p_value'] < 0.001:
        print(" ***")
    elif results['p_value'] < 0.01:
        print(" **")
    elif results['p_value'] < 0.05:
        print(" *")
    else:
        print(" (not significant)")

    # Interpretation
    if results['p_value'] < 0.05:
        direction = "higher" if results['difference'] > 0 else "lower"
        print(f"→ Statistically significant: Female AUROC is {direction} than male AUROC")
    else:
        print(f"→ No statistically significant difference between female and male AUROCs")

# Create summary DataFrame
print("\n" + "=" * 80)
print("SUMMARY TABLE")
print("=" * 80)

df_significance = pd.DataFrame(significance_results)

# Format for display
df_display = df_significance.copy()
df_display['female_auroc'] = df_display['female_auroc'].apply(lambda x: f"{x:.4f}")
df_display['male_auroc'] = df_display['male_auroc'].apply(lambda x: f"{x:.4f}")
df_display['difference'] = df_display['difference'].apply(lambda x: f"{x:+.4f}")
df_display['ci_95'] = df_display.apply(
    lambda row: f"[{row['ci_lower']:.4f}, {row['ci_upper']:.4f}]", axis=1
)
df_display['p_value_formatted'] = df_display['p_value'].apply(
    lambda x: f"{x:.4f}" if x >= 0.001 else "<0.001"
)
df_display['significant'] = df_display['p_value'].apply(
    lambda x: "***" if x < 0.001 else "**" if x < 0.01 else "*" if x < 0.05 else "ns"
)

# Select columns for display
summary_table = df_display[[
    'diagnostic_method', 'female_auroc', 'male_auroc',
    'difference', 'ci_95', 'p_value_formatted', 'significant',
    'n_female', 'n_male'
]]

summary_table.columns = [
    'Method', 'Female AUROC', 'Male AUROC',
    'Difference', '95% CI', 'P-value', 'Sig.',
    'N (F)', 'N (M)'
]

print(summary_table.to_string(index=False))
print("\nSignificance levels: *** p<0.001, ** p<0.01, * p<0.05, ns = not significant")
print("=" * 80 + "\n")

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
df_final_age = df_final.dropna(subset=["age_group"]).sort_values(["diagnostic_method_wo_ch", "age_group"])

# ------
# 2: Plot 4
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

ax.set_xlabel("Age")
ax.set_ylabel("Accuracy (AUROC)")
ax.set_title("Accuracy in age groups across diagnostic methods")
ax.tick_params(axis="x", rotation=45)
ax.legend(title="Diagnostic method") #, bbox_to_anchor=(1.02, 1), loc="upper left")

plt.tight_layout()
plt.show()


