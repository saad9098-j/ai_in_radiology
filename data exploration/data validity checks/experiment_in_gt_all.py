import numpy as np
import pandas as pd

"""
"gt_average_XX; Average of ground truth ... (us, vietnam, all, EXPERIMENT)"
Is gt_average_all calculated with probabilities of US + Vietnam AND experiment radiologists?
Answer: No, just US + Vietnam.
"""

pd.set_option('display.max_columns', 8)
pd.set_option("display.width", 240)

study = pd.read_parquet('../original_dataset_study.parquet')
gt_original = study[["patient_id","pathology","gt_average_us","gt_average_vietnam","gt_average_all","gt_binary_simple_all"]].drop_duplicates().loc[lambda df: df["gt_average_all"] > 0]
print("Rows of gt_original after deduplication: "+str(gt_original.shape[0]))
print(gt_original.head(20))

study2 = pd.read_parquet('../original_dataset_study.parquet')
gt_study2 = study2[["patient_id","pathology","probability","group_ground_truth"]].loc[lambda df: df["group_ground_truth"]]
gt_calc = (gt_study2[["patient_id","pathology","probability"]]
           .groupby(["patient_id","pathology"])
           .mean("probability")
           .rename(columns={"probability": "gt_average_all_calc"})).loc[lambda df: df["gt_average_all_calc"] > 0]
# print(gt_calc.head(20))
print("Rows of gt_calc after avg-calculation: "+str(gt_calc.shape[0]))

gt_comparison = (gt_original[["patient_id","pathology","gt_average_all"]]
                 .rename(columns={"gt_average_all": "gt_average_all_original"})
                 .merge(gt_calc, on=["patient_id","pathology"]))
# print(gt_comparison.head(20))

gt_comparison["gt_average_all_calc_equals_original"] = np.isclose(
    gt_comparison["gt_average_all_original"],
    gt_comparison["gt_average_all_calc"],
    atol=1e-4, # absolute tolerance: ∣a - b∣ <= 0.0001 (atol)
    rtol=0 # ignore relative tolerance: ∣a - b∣ <= atol + rtol × ∣b∣
)
print("\nComparing gt_average_all with absolute tolerance of <= 0.0001")
print(gt_comparison["gt_average_all_calc_equals_original"].value_counts().reindex([True, False], fill_value=0))