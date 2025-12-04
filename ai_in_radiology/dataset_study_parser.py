import csv

def writeDatasetCSV(rows: int, newCsvName: str) -> str:

    readTxtFilename = r'ai_in_radiology\dataset_study.txt'
    writeCsvFilename = 'ai_in_radiology\\' + newCsvName + ".csv"

    try:
        with (
            open(readTxtFilename, mode='r', encoding='utf-8') as txtRead, \
            open(writeCsvFilename, mode='w', newline='', encoding='utf-8') as csvOut):

            # columns = txtRead.readline().strip().split('\t')
            # print("Columns: " + ", ".join(columns))
            writer = csv.writer(csvOut, delimiter=';')

            index = 0
            for line in txtRead:
                column = line.strip().split("\t")
                writer.writerow(column)
                if index == rows: break
                index += 1

        print(f"Die Datei '{writeCsvFilename}' wurde erfolgreich erstellt.")
        return writeCsvFilename

    except Exception as e:
        print(f"Ein Fehler ist aufgetreten: {e}")