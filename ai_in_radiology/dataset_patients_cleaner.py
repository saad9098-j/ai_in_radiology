import pandas as pd
import re

"""
solve the missing age values in the indication column
:param row_list: the row string of indication split by ','
:return row_list: the same row_list with 'Unknown age' if missing
"""
def normalize_age(row_list):
    is_missing_or_invalid = (
        len(row_list) == 0  # 1. If the list is completely empty
        or (
            row_list[0] != "Unknown age"  # 2. If it's not "Unknown age"
            and not re.search(r"\d+\s*years of age", row_list[0].strip()) # 3. And it doesn't match the age format
        )
    )

    if is_missing_or_invalid:
        # print(f"Adding 'Unknown age' to: {row_list}")
        row_list.insert(0, "Unknown age")
    
    return row_list

# read the csv
df = pd.read_csv("dataset_patients.csv")

# dimensions to check if we have output for all patients
print(f"dimentions of df are: {df.shape}")

# empty lists to hold separate parameters of indication
age = []
gender = []
symptoms = []

# iterating over each row in the df
for i, row in df.iterrows():
    s = row["indication"].split(',')
    row_str = normalize_age(s)
    
    age.append(row_str[0])
    # TODO: append also gender at pos2 and symptoms at pos3 after normalizing if needed
    
# check if the array has values for all patients
print(f"the length of age is: {len(age)}")
# print(f"the length of age is: {len(age)}")
# print(f"the length of gender is: {len(gender)}")
# print(f"the length of symptoms is: {len(symptoms)}")
