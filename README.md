# AI and medicine
**How does AI influence the detection of human illness using radiology, particularly among different patient subgroups?**

## Concepts
* **AI(-assistance)**: AI predicts illnesses based on training on similar, labelled scans with or without illnesses. The radiologist may use these predictions as part of their information environment for their own diagnosis.
* **Radiology** utilizes scans for visualizing bone structure (X-ray), tissues (MRI) and movement of organs (ultrasound) to detect signs of illness or unhealthy developments.
* **Patient subgroups** are distinct by characteristics that result in different biological characteristics, e.g. gender, age.
* **Diagnostic performance**:
   * Accuracy: Share of false positives and negatives
   * Efficiency: Time for diagnosis
* **Human illnesses** are illnesses that impede the physical health of the human body.

## Dataset
https://www.nature.com/articles/s41597-025-05054-0

### Variables in _dataset_study_:
#### AI-assistance:
- _with_ai_: Indicator if radiologist had access to diagnosis by Artificial Intelligence
- _treatment_: Information environment, i.e. whether clinical history and/or AI were provided

#### Human illness
- data includes only human patients => all fields relate to human illnesses
- _level_: Position in pathology hierarchy
- _severity_: Response to severity question

#### Diagnostic performance
- Efficiency
  - _active_time_: Time spent actively working on case (in seconds)
- Accuracy
  - _pathology_: Indicator if pathology was diagnosed (by either ground truth, non-ground truth radiologist or AI)
  - _probability_: Reported by radiologist on interface slider
  - _alg_pred_: AI prediction
  - _group_ground_truth_: Indicator if the radiologist is a ground truth radiologist to calculate share of false positives/negatives of non-ground truth radiologists and AI

### Variables in _dataset_patients_:
#### Patient subgroups
- _age_
- _gender_
- _patient_id_ links _dataset_patients_ and _dataset_study_

# Operationalization
## DQ1: Are AI predictions better than radiologist diagnostic performance overall, with patient history and/or with AI assistance?
### IVs in dataset_study:
- with_ai
- treatment

### DVs in dataset_study:
- active_time
- pathology
- probability
- alg_pred
- group_ground_truth

## DQ2: How do patient subgroups impact diagnostic performance of (AI-assisted) radiologists and AI?
### IVs in dataset_patients:
- age
- gender

### DVs in dataset_study:
Same as DQ1

## DQ3: How do pathology characteristics influence diagnostic performance?
### IVs in dataset_study:
- Position in pathology hierarchy
- Response to severity question
- Response to size question

### DVs in dataset_study:
Same as DQ1

## DQ4: How does AI influence diagnostic performance under different circumstances?
### IVs in dataset_study:
- inventive_round: Incenctive for correct diagnosis was provided
- total_num_rounds: Total number of reads by one radiologist => experience of radiologist
- round: Number of patient-cases read within radiologist-session => fatigue indicator

### DVs in dataset_study:
Same as DQ1

# Authors
Moritz Christian Reischl, Saad Aldeen Mnowar, Emi Maliqi, Melissa Di Giovanni