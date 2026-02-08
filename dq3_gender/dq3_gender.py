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
# Functions
# ------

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

def apply_y_grid_dynamic(ax, pad_frac=0.05, tick_step=None):
    # collect all y-data from bars and lines
    ys = []

    # bars
    for c in ax.containers:
        if hasattr(c, "datavalues"):
            ys.extend([v for v in c.datavalues if np.isfinite(v)])

    # lines
    for line in ax.lines:
        y = line.get_ydata()
        ys.extend([v for v in y if np.isfinite(v)])

    if ys:
        ymin, ymax = min(ys), max(ys)
        pad = pad_frac * (ymax - ymin) if ymax != ymin else 0.01
        ax.set_ylim(ymin - pad, ymax + pad)

        if tick_step is not None:
            start = np.floor((ymin - pad) / tick_step) * tick_step
            end   = np.ceil((ymax + pad) / tick_step) * tick_step
            ax.set_yticks(np.arange(start, end + tick_step/2, tick_step))

    ax.grid(axis="y", which="major", color="0.8", linewidth=0.6)

def bootstrap_auc_two_group_stats(
    y_true_a, y_score_a,
    y_true_b, y_score_b,
    n_boot, alpha=0.05, seed=0
):
    """
    Bootstrap stats for two independent groups A and B:
      - auc_a, ci_a_low, ci_a_high
      - auc_b, ci_b_low, ci_b_high
      - diff = auc_a - auc_b, ci_diff_low, ci_diff_high
      - p_value (two-sided, H0: diff = 0) based on bootstrap diff distribution
    """
    y_true_a = np.asarray(y_true_a); y_score_a = np.asarray(y_score_a)
    y_true_b = np.asarray(y_true_b); y_score_b = np.asarray(y_score_b)

    # Need both classes in each group for AUROC
    if np.unique(y_true_a).size < 2 or np.unique(y_true_b).size < 2:
        return {
            "auc_a": np.nan, "ci_a_low": np.nan, "ci_a_high": np.nan,
            "auc_b": np.nan, "ci_b_low": np.nan, "ci_b_high": np.nan,
            "diff": np.nan, "ci_diff_low": np.nan, "ci_diff_high": np.nan,
            "p_value": np.nan,
            "n_boot_used": 0
        }

    auc_a = roc_auc_score(y_true_a, y_score_a)
    auc_b = roc_auc_score(y_true_b, y_score_b)
    observed_diff = auc_a - auc_b

    rng = np.random.default_rng(seed)

    n_a = len(y_true_a); idx_a = np.arange(n_a)
    n_b = len(y_true_b); idx_b = np.arange(n_b)

    boot_a = []
    boot_b = []
    boot_diff = []

    for _ in range(n_boot):
        sa = rng.choice(idx_a, size=n_a, replace=True)
        sb = rng.choice(idx_b, size=n_b, replace=True)

        # skip degenerate resamples
        if np.unique(y_true_a[sa]).size < 2 or np.unique(y_true_b[sb]).size < 2:
            continue

        ba = roc_auc_score(y_true_a[sa], y_score_a[sa])
        bb = roc_auc_score(y_true_b[sb], y_score_b[sb])

        boot_a.append(ba)
        boot_b.append(bb)
        boot_diff.append(ba - bb)

    if len(boot_diff) == 0:
        return {
            "auc_a": auc_a, "ci_a_low": np.nan, "ci_a_high": np.nan,
            "auc_b": auc_b, "ci_b_low": np.nan, "ci_b_high": np.nan,
            "diff": observed_diff, "ci_diff_low": np.nan, "ci_diff_high": np.nan,
            "p_value": np.nan,
            "n_boot_used": 0
        }

    boot_a = np.asarray(boot_a)
    boot_b = np.asarray(boot_b)
    boot_diff = np.asarray(boot_diff)

    ci_a_low, ci_a_high = np.quantile(boot_a, [alpha/2, 1 - alpha/2])
    ci_b_low, ci_b_high = np.quantile(boot_b, [alpha/2, 1 - alpha/2])
    ci_d_low, ci_d_high = np.quantile(boot_diff, [alpha/2, 1 - alpha/2])

    # two-sided p-value from bootstrap diff distribution
    p = 2 * min(np.mean(boot_diff <= 0), np.mean(boot_diff >= 0))
    p = float(min(p, 1.0))

    return {
        "auc_a": auc_a, "ci_a_low": ci_a_low, "ci_a_high": ci_a_high,
        "auc_b": auc_b, "ci_b_low": ci_b_low, "ci_b_high": ci_b_high,
        "diff": observed_diff, "ci_diff_low": ci_d_low, "ci_diff_high": ci_d_high,
        "p_value": p,
        "n_boot_used": int(len(boot_diff))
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

# ------
# Preprocessing Step 3: join merge study and patient data
# ------
pd.set_option("display.max_columns", None)
pd.set_option("display.max_colwidth", None)

patients_df = pd.read_parquet(raw_data_folder / "df_patients_grouped.parquet")
# print(patients_df.head())
# Check if each patient_id is unique for 1:n relationship (avoid n:m)
print("Are patient_ids unique? ", str(patients_df["patient_id"].is_unique), "\n")

df_all = study_df.merge(patients_df, how="outer", on="patient_id") # Join with nulls in columns of other df if there is no patient_id match

bar_colors = [method_color[m] for m in hue_order]

# ================================
# dq3_gender: AUROC by gender across diagnostic methods
# ================================

# 1) Remove nas and normalize gender
df_gender = (
    df_all[["gender", "diagnostic_method_wo_ch", "binary_ground_truth", "prediction"]]
    .dropna()
    .copy()
)

df_gender["gender_group"] = df_gender["gender"].apply(normalize_gender)

# 2) Calculate AUROC per combination of diagnostic_method × gender
df_gender_auroc = (
    df_gender
    .groupby(["diagnostic_method_wo_ch", "gender_group"], observed=False)[["prediction", "binary_ground_truth"]]
    .apply(lambda g: auroc_safe(g["binary_ground_truth"], g["prediction"]), include_groups=False)
    .reset_index(name="auroc")
)

# ------
# Plot 1: diagnostic method on x-axis, AUROC on y-axis, gender in legend
# ------

gender_plot_df = (
    df_gender_auroc
    .pivot_table(
        index="diagnostic_method_wo_ch", # x-axis
        columns="gender_group",
        values="auroc",
        aggfunc="mean"
    )
    .reindex(index=hue_order) # keep method order
)

ax = gender_plot_df.plot(kind="bar", rot=0, width=0.85, edgecolor="black", linewidth=0.6)
ax.set_axisbelow(True)
apply_y_grid(ax)

ax.set_ylim(0.5, 1.0)
ax.set_title("Accuracy across diagnostic methods by gender")
ax.set_xlabel("Diagnostic method")
ax.set_ylabel("Accuracy (AUROC)")

# no colors but hatches to not confuse with diagnostic methods
hatches = ["///", "oo"]
methods = list(gender_plot_df.index)

for container, hatch in zip(ax.containers, hatches):
    for j, bar in enumerate(container):
        method = methods[j]
        bar.set_facecolor(method_color[method])
        bar.set_hatch(hatch)

# label bars
for container in ax.containers:
    ax.bar_label(container, fmt="%.4f", padding=5)

# legend with matching patterns
handles = [
    mpatches.Patch(facecolor="white", edgecolor="black", hatch=hatches[i], label=col)
    for i, col in enumerate(gender_plot_df.columns)
]
ax.legend(handles=handles, title="Gender", loc="upper left")

# recolor bars by method (x-axis category) + apply hatch by gender
methods = list(gender_plot_df.index)
for container, hatch in zip(ax.containers, hatches):
    for j, bar in enumerate(container): # j = method index along x
        method = methods[j]
        bar.set_facecolor(method_color[method]) # background color = method
        bar.set_hatch(hatch) # pattern = gender

res_dir = REPO_ROOT / "dq3_gender" / "results"
res_dir.mkdir(parents=True, exist_ok=True)
figure_name = "gender_diagnostic_methods_auroc.png"
res_path = res_dir / figure_name
plt.tight_layout()
plt.savefig(res_path, dpi=300, bbox_inches="tight")
print(f"Saved {figure_name} to: {res_path}")
plt.show()

# N (data points) per bar = number of samples in each method × gender group
bar_counts = (
    df_gender
    .groupby(["diagnostic_method_wo_ch", "gender_group"])
    .size()
    .rename("n_points")
    .reset_index()
    .pivot(index="diagnostic_method_wo_ch", columns="gender_group", values="n_points")
    .reindex(index=hue_order)
)
bar_counts_fm = bar_counts.reindex(columns=["female", "male"]).fillna(0)

shares_fm = bar_counts_fm.div(bar_counts_fm.sum(axis=1).replace(0, np.nan), axis=0)
shares_fm = shares_fm.rename(columns={"female": "share_female", "male": "share_male"})

# table: counts + shares
counts_and_shares = bar_counts_fm.astype(int).join(shares_fm)

print("\nFemale/male counts and shares per diagnostic method:")
print(counts_and_shares.to_string(float_format=lambda x: f"{x:.3f}"))

# ------
# Plot 2: Plot 1 with confidence interval
# ------

# AUROC per condition and gender incl. significance test (p-values and 95 % confidence intervall)
# no DeLong because it requires the same patients being in both datasets
print("Calculate confidence intervals per bar, i.e. AUROC: 1. resample randomly, 2. calculate AUROC (n_boot = 1000), 3. use distribution of 1000 AUROC scores to calculate confidence interval. This takes some time...")
df_method_stats = (
    df_gender[df_gender["gender_group"].isin(["female", "male"])]
    .groupby("diagnostic_method_wo_ch", observed=False)[["gender_group", "binary_ground_truth", "prediction"]]
    .apply(lambda g: pd.Series(
        bootstrap_auc_two_group_stats(
            g.loc[g["gender_group"] == "female", "binary_ground_truth"].to_numpy(),
            g.loc[g["gender_group"] == "female", "prediction"].to_numpy(),
            g.loc[g["gender_group"] == "male", "binary_ground_truth"].to_numpy(),
            g.loc[g["gender_group"] == "male", "prediction"].to_numpy(),
            n_boot=1000, alpha=0.05, seed=0
        )
    ))
    .reindex(hue_order)
)

# p-values per method for labeling
pvals_by_method = df_method_stats["p_value"].to_dict()

# build the method×gender AUROC+CI table used for plotting + CI lookup
df_gender_auroc_ci = (
    pd.concat([
        df_method_stats.rename(columns={"auc_a": "auroc", "ci_a_low": "ci_low", "ci_a_high": "ci_high"})
                      .assign(gender_group="female")[["auroc", "ci_low", "ci_high", "gender_group"]],
        df_method_stats.rename(columns={"auc_b": "auroc", "ci_b_low": "ci_low", "ci_b_high": "ci_high"})
                      .assign(gender_group="male")[["auroc", "ci_low", "ci_high", "gender_group"]],
    ])
    .reset_index()  # brings diagnostic_method_wo_ch back as a column
    .set_index(["diagnostic_method_wo_ch", "gender_group"])
)

gender_plot_df_ci = (
    df_gender_auroc_ci["auroc"]
    .unstack("gender_group")
    .reindex(index=hue_order)
)

ax = gender_plot_df_ci.plot(kind="bar", rot=0, width=0.85, edgecolor="black", linewidth=0.6)
ax.set_axisbelow(True)
apply_y_grid(ax)

ax.set_title("Accuracy across diagnostic methods by gender")
ax.set_xlabel("Diagnostic method")
ax.set_ylabel("Accuracy (AUROC)")
apply_y_grid_dynamic(ax, tick_step=0.05)

# no colors but hatches to not confuse with diagnostic methods
hatches = ["///", "oo"]
methods = list(gender_plot_df_ci.index)

for container, hatch in zip(ax.containers, hatches):
    for j, bar in enumerate(container):
        method = methods[j]
        bar.set_facecolor(method_color[method])
        bar.set_hatch(hatch)

# legend with matching patterns
handles = [
    mpatches.Patch(facecolor="white", edgecolor="black", hatch=hatches[i], label=col)
    for i, col in enumerate(gender_plot_df_ci.columns)
]
ax.legend(handles=handles, title="Gender", loc="upper left")

# recolor bars by method (x-axis category) + apply hatch by gender
methods = list(gender_plot_df_ci.index)
for container, hatch in zip(ax.containers, hatches):
    for j, bar in enumerate(container): # j = method index along x
        method = methods[j]
        bar.set_facecolor(method_color[method]) # background color = method
        bar.set_hatch(hatch) # pattern = gender

# visualize confidence intervalls as spans from tip of bars
ymin, ymax = ax.get_ylim()
pad = 0.02 * (ymax - ymin)

for j, gender in enumerate(gender_plot_df_ci.columns):
    container = ax.containers[j]

    for i, patch in enumerate(container):
        method = gender_plot_df_ci.index[i]

        lo = float(df_gender_auroc_ci.loc[(method, gender), "ci_low"])
        hi = float(df_gender_auroc_ci.loc[(method, gender), "ci_high"])

        x = patch.get_x() + patch.get_width() / 2.0
        cap = patch.get_width() * 0.25

        ax.vlines(x, lo, hi, color="tab:red", linewidth=2.0, zorder=6)
        ax.hlines([lo, hi], x - cap, x + cap, color="tab:red", linewidth=2.0, zorder=6)

print("\nP-values (female vs male AUROC) per diagnostic method")

for method in hue_order:
    if method not in df_method_stats.index:
        print(f"{method:>8}: p=n/a  (missing method)")
        continue

    p = df_method_stats.loc[method, "p_value"]
    sig = "significant" if (np.isfinite(p) and p < 0.05) else "not significant"
    stars = p_to_stars(p)

    # optional: also show AUROCs
    auc_f = df_method_stats.loc[method, "auc_a"]  # female
    auc_m = df_method_stats.loc[method, "auc_b"]  # male

    print(f"{method:>8}: p={p_to_label(p):>6}  {stars:>3}  → {sig}   "
          f"(female AUC={auc_f:.3f}, male AUC={auc_m:.3f})")

print("Stars: * p<0.05, ** p<0.01, *** p<0.001, ns = not significant\n")

figure_name = "gender_confidence_interval.png"
res_path = res_dir / figure_name
plt.tight_layout()
plt.savefig(res_path, dpi=300, bbox_inches="tight")
print(f"Saved {figure_name} to: {res_path}")
plt.show()