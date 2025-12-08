import csv
import pandas as pd

# Convert dataset_study from .txt to .parquet with row count
def writeDatasetParquet(newName: str, row_limit: int = None) -> str:

    readTxtFilename = r'ai_in_radiology\dataset_study.txt'
    writeParquetFilename = f'ai_in_radiology/{newName}.parquet'

    try:
        # Read TXT as DataFrame
        df = pd.read_csv(
            readTxtFilename,
            sep="\t",
            encoding="utf-8",
            nrows=row_limit  # None = read all rows
        )

        df.to_parquet(writeParquetFilename)
        print(f"Die Parquet-Datei '{writeParquetFilename}' wurde erfolgreich erstellt.")
        return writeParquetFilename

    except Exception as e:
        print(f"Ein Fehler ist aufgetreten: {e}")
        return None
