import pandas as pd
import re

def parse_indication(indication_text):
    """
    Store age, gender and symptoms from 'indication' column in dataset_patients_cleaned.parquet.
    Read with: pd.read_parquet("dataset_patients_cleaned.parquet").
    :param indication_text: the row string of indication split by ','
    :return: the same row_list with None if missing
    """

    if not isinstance(indication_text, str):
        return pd.Series([None, None, None])

    # Extract age
    age_match = re.search(r'(\d+)\s+years', indication_text)
    age: int
    if age_match:
        age = int(age_match.group(1)) # None if "Unknown age" or missing, group(1) => the digits prior search text
        if age == 118 or age == 119: # 10+ times age of 118 or 119 => not plausible
            age = None
    else:
        age = None # Outside int, because it doesn't accept None
    # print("age: "+str(age))

    # Extract gender
    gender_match = re.search(r'\b(Male|Female)\b', indication_text, re.IGNORECASE)
    gender = gender_match.group(1).capitalize() if gender_match else None # None if "Unknown" or missing, group(1) => the digits prior search text, sometimes lowercase
    # print("gender: "+str(gender))

    # Remove the extracted age + gender portion to get the remaining symptoms
    cleaned = indication_text
    cleaned = re.sub(r'\d+\s+years of age,?\s*', '', cleaned, flags=re.IGNORECASE) # removes digits and spaces prior 'years of age', optional comma and optional spaces after
    cleaned = re.sub(r'\bFemale\b,?\s*|\bMale\b,?\s*', '', cleaned, flags=re.IGNORECASE) # removes 'Female' or 'Male' with word boundaries, optional comma and optional spaces after
    symptoms = cleaned.strip(" ,.") # removes commas at the beginning or end of the remaining string
    # print("symptoms: "+str(symptoms))

    return pd.Series([age, gender, symptoms])

# Read the csv
raw = pd.read_csv("dataset_patients.csv")

# Dimensions to check if we have output for all patients
print(f"dimentions of df are: {raw.shape}")

# Store patient data as a df for easy joining via patient_id
patient_df = pd.DataFrame(columns=["patient_id","age","gender","symptoms"])
patient_df["patient_id"] = raw["patient_id"] # column storage => column operations run in C-speed (fast), row loops in Python-speed (slow)
patient_df[["age", "gender", "symptoms"]] = raw["indication"].apply(parse_indication)

# create age groups
age_bins = list(range(0, 121, 10))
age_labels = [f"{i}-{i + 9}" for i in range(0, 120, 10)]

patient_df["age_group"] = pd.cut(
    patient_df["age"],
    bins=age_bins,
    labels=age_labels,
    right=False  # 0–9, 10–19, etc. (left-inclusive)
)

# Take a look at final table
print(patient_df)

""" 
Store dataset_patients as cleaned parquet which preserves all dtypes exactly.
Requires: pip install pyarrow in terminal
Read with: pd.read_parquet("dataset_patients_cleaned.parquet") 
"""
patient_df.to_parquet("dataset_patients_cleaned.parquet", index=False)
