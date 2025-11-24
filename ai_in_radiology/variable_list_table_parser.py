## created by Emi, Saad
## variable list table is table 1 in the study!!

import csv

table_data = [
    {'Variable': 'uid_clean', 'Data Type': 'str', 'Range': '', 'Description': 'Radiologist-session identifier'},
    {'Variable': 'experiment_id', 'Data Type': 'str', 'Range': '', 'Description': 'Radiologist identifier'},
    {'Variable': 'experiment_session', 'Data Type': 'int', 'Range': '0, 1, 2, 3', 'Description': 'Session number'},
    {'Variable': 'design', 'Data Type': 'dbl', 'Range': '1, 2, 3', 'Description': 'Design arm'},
    {'Variable': 'patient_id', 'Data Type': 'int', 'Range': '', 'Description': 'Patient identifier'},
    {'Variable': 'pathology', 'Data Type': 'str', 'Range': '', 'Description': 'Pathology'},
    {'Variable': 'round', 'Data Type': 'long', 'Range': '[1, 100] N', 'Description': 'Patient-case read sequence within radiologist-session (minimum value is 1)'},
    {'Variable': 'treat', 'Data Type': 'int', 'Range': '0, 1', 'Description': 'Indicator if radiologist selected treat/follow-up. Missing for pathologies where it was deemed not relevant'},
    {'Variable': 'treatment', 'Data Type': 'str', 'Range': '', 'Description': 'Information environment under which case was read IN (NIN): Clinical history was (was not) provided, AI (NAI): Al assistance was (was not) provided, warmup: Practice image before the experiment started.'}, # Die Originaltabelle hat hier eine etwas unklare Struktur
    {'Variable': 'level', 'Data Type': 'int', 'Range': '0, 1, 2, 3', 'Description': 'Position in pathology hierarchy (e.g. level 0 is top-level)'},
    {'Variable': 'visible', 'Data Type': 'int', 'Range': '0, 1', 'Description': 'Indicator if pathology was visible when rad submitted case'},
    {'Variable': 'probability', 'Data Type': 'dbl', 'Range': '[0, 1]', 'Description': 'Probability radiologist reported on interface slider'},
    {'Variable': 'severity', 'Data Type': 'str', 'Range': '', 'Description': 'Response to severity question, when relevant'},
    {'Variable': 'size', 'Data Type': 'str', 'Range': '', 'Description': 'Response to size question, when relevant'},
    {'Variable': 'position', 'Data Type': 'str', 'Range': '', 'Description': 'Response to position question, when relevant'},
    {'Variable': 'active_time', 'Data Type': 'dbl', 'Range': '', 'Description': 'Time spent actively working on case (in seconds)'},
    {'Variable': 'raw_time', 'Data Type': 'dbl', 'Range': '', 'Description': 'Total time spent on case (in seconds)'},
    {'Variable': 'num_clicks', 'Data Type': 'dbl', 'Range': '', 'Description': 'Number of clicks on a case'},
    {'Variable': 'group_vietnam', 'Data Type': 'int', 'Range': '0, 1', 'Description': 'Indicator if the radiologist is from VinMac healthcare system, Vietnam'},
    {'Variable': 'group_teleradiology', 'Data Type': 'int', 'Range': '0, 1', 'Description': 'Indicator if the radiologist is from a tele radiology company'},
    {'Variable': 'group_pilot', 'Data Type': 'int', 'Range': '0, 1', 'Description': 'Indicator if the radiologist is from the experiment pilot'},
    {'Variable': 'group_ground_truth', 'Data Type': 'int', 'Range': '0, 1', 'Description': 'Indicator if the radiologist is a ground truth radiologist'},
    {'Variable': 'inventive_round', 'Data Type': 'int', 'Range': '0, 1', 'Description': 'Indicator if incentives for correct diagnosis were provided'},
    {'Variable': 'total_num_rounds', 'Data Type': 'long', 'Range': '[65, 100]', 'Description': 'The total number of reads by one radiologist'},
    {'Variable': 'chexbert_label', 'Data Type': 'dbl', 'Range': '0, 1', 'Description': 'ChexBert label for this case / pathology'},
    {'Variable': 'alg_pred', 'Data Type': 'dbl', 'Range': '[0, 1]', 'Description': 'AI prediction'},
    {'Variable': 'with_ai', 'Data Type': 'byte', 'Range': '0, 1', 'Description': 'Indicator if radiologist had access to AI'},
    {'Variable': 'with_ch', 'Data Type': 'byte', 'Range': '0, 1', 'Description': 'Indicator if radiologist had access to CH'},
    {'Variable': 'gt_average_XX', 'Data Type': 'dbl', 'Range': '[0, 1]', 'Description': 'Average of ground truth probabilities for group XX (us, vietnam, all, experiment)'},
    {'Variable': 'gt_binary_simple_XX', 'Data Type': 'long', 'Range': '0, 1', 'Description': 'Binary ground truth based on simple average for group XX'},
    {'Variable': 'gt_average_active_time_XX', 'Data Type': 'dbl', 'Range': '(35, 344)', 'Description': 'Average active time of the GT radiologists'}
]

# Die Spaltenüberschriften für die CSV-Datei
fieldnames = ['Variable', 'Data Type', 'Range', 'Description']

# Der Name der zu erstellenden CSV-Datei
filename = 'variable_list.csv'

try:
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames, delimiter=';')
        
        writer.writeheader()
        
        writer.writerows(table_data)

    print(f"Die Datei '{filename}' wurde erfolgreich erstellt.")
    
except Exception as e:
    print(f"Ein Fehler ist aufgetreten: {e}")