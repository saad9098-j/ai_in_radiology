import csv
import pandas as pd

def writeDatasetParquet(new_name: str, row_limit: int = None) -> str:
    """
    Convert .txt file with tab "\\t" as separator to parquet
    :param new_name: the title of the new file without suffix
    :param row_limit: optionally the number of rows to store, default: all
    :return: the file name that was created as parquet
    """

    readTxtFilename = r'ai_in_radiology\dataset_study.txt'
    writeParquetFilename = f'ai_in_radiology/{new_name}.parquet'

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
