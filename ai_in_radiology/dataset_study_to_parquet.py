import csv
import pandas as pd

"""
Generates .parquet-file identical to dataset_study.txt.
Read with: pd.read_parquet("dataset_study.parquet") 
"""

new_name = "dataset_study"

readTxtFilename = r'ai_in_radiology\dataset_study.txt'
writeParquetFilename = f'ai_in_radiology/{new_name}.parquet'

try:
    # Read TXT as DataFrame
    df = pd.read_csv(
        readTxtFilename,
        sep="\t",
        encoding="utf-8",
        nrows=None  # read all rows
    )

    df.to_parquet(writeParquetFilename)
    print(f"Die Parquet-Datei '{writeParquetFilename}' wurde erfolgreich erstellt.")

except Exception as e:
    print(f"Ein Fehler ist aufgetreten: {e}")
