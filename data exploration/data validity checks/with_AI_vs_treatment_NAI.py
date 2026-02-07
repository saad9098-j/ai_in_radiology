import pandas as pd

"""
Is field with_AI identical to "AI" in field treatment in dataset_study?
Answer: Yes
"""

study = pd.read_parquet("../original_dataset_study.parquet")
study = study[["uid_clean","treatment","with_ai"]]
study["with_ai_treatment"] = study["treatment"].str.contains("_AI")
study["with_ai_equal_treatment_ai"] = study["with_ai_treatment"].equals(study["with_ai"])
print(study["with_ai_equal_treatment_ai"].value_counts().reindex([True, False], fill_value=0))