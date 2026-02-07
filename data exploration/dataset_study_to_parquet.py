import csv
import pandas as pd

"""
Generates .parquet-file identical to dataset_study.txt.
Read with: pd.read_parquet("original_dataset_study.parquet") 
"""

new_name = "dataset_study"

readTxtFilename = r'dataset_study.txt'
writeParquetFilename = f'{new_name}.parquet'

# Read TXT as DataFrame
df = pd.read_csv(
    readTxtFilename,
    sep="\t",
    encoding="utf-8",
    nrows=None  # read all rows
)

df.to_parquet(writeParquetFilename)
print(f"Die Parquet-Datei '{writeParquetFilename}' wurde erfolgreich erstellt.")
