# Research question
## How does AI(-assistance) influence the diagnostic performance of detecting pathologies using radiology**# 
**How does AI influence the detection of human illness using radiology and genomics, particularly among different patient subgroups?


## Concepts
### AI in radiology
* influence: show correlation between diagnoses of AI and of radiologists ??
* **AI(-assistance)**: The radiologist may use the AI predictions as part of their information environment for their own diagnosis. 
* **Radiology** utilizes breast scans for visualizing bone structure (X-ray) to detect pathologies
* **Diagnostic performance**:
   * Accuracy: Share of false positives and negatives 
   * Efficiency: Time for diagnosis
* **Pathologies** are illnesses that impede the physical health of the human body.
### AI in genomics
* **ClinVar** is the massive database where doctors and labs have deposited their findings for over a decade. It documents how many times a specific variant has been seen, and what the medical consensus is on its effect.
* **CADD** is the AI model (specifically, the Support Vector Machine) that combines over 60 evolutionary and genomic features. It was trained to distinguish between evolutionary survivors and evolutionary losers.
## Datasets & APIs
* Radiology study: https://www.nature.com/articles/s41597-025-05054-0 ; the AI used is CheXpert. CheXpert is a deep learning algorithm trained on 224,316 chest radiographs of 65,240 patients and uses only the X-ray image to predict the prevalence of fourteen thoracic pathologies. 
* Plan B: genomics:
  * BRCA1 gene (breast cancer): https://www.ncbi.nlm.nih.gov/clinvar/?term=%22BRCA1%22%5BGENE%5D&redir=gene
  * SCN1A gene (epilepsy gene): 
  * HFE gene (Iron Overload gene): 
  * https://cadd.gs.washington.edu/api but might also use https://myvariant.info/ as an integrator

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
- _X_: contains age, gender and clinical history seperated bz commas
- _patient_id_ links _dataset_patients_ and _dataset_study_
- this dataset is dirty!!

### Variables in _dataset_clinvar_:
- #### Ground truth: _germline.classification_ either benign or pathogenic
- #### Molecular address of the mutation for the api requests:
  1. 1st Priority: _dbSNP.ID_
  2. 2nd Priority: _Canonicial.SPDI_ to construct the HGVS_id

# Operationalization
## DQ1: Are AI predictions more accurate than radiologist diagnostic performance without AI assistance?
### IVs in dataset_study:
- treatment

### DVs in dataset_study:
- pathology
(- probability) (wie sicher ist sich der Radiologe, data cleaning)
- alg_pred
- group_ground_truth

## DQ2: (Saad/Emi) Comparison between dignostic performance of radiologists without and with AI assistance?

## DQ3: How does age impact diagnostic performance of radiologists without AI, with AI-assistance and AI?
### IVs in dataset_patients:
- age

### DVs in dataset_study:
- pathology
- alg_pred
- gt_average_all

## Potential other DQs: How do pathology characteristics influence diagnostic performance?
### IVs in dataset_study:
- Position in pathology hierarchy
- Response to severity question
- Response to size question

### DVs in dataset_study:
Same as DQ1

## DQ4: (Melissa) How does AI diagnostic accuracy vary across gender subgroups compared to radiologists?
### IVs in dataset_patients:
- gender

### DVs in dataset_patients:


## DQ5: How does AI influence diagnostic performance under different circumstances?
### IVs in dataset_study:
- inventive_round: Incenctive for correct diagnosis was provided
- total_num_rounds: Total number of reads by one radiologist => experience of radiologist
- round: Number of patient-cases read within radiologist-session => fatigue indicator

### DVs in dataset_study:
Same as DQ1

## DQ6: How does the pre-trained evolutionary AI score (CADD score) relate to real-world clinical pathogenicity in BRCA1 genetic variants?
### IVs:
- CADD Score: the classification of the pathogenicity predicted by the AI obtained using the API

### DVs in dataset_clinvar_BRCA1:
- _gremlin.classification_: archived reports of the variation

## DQ7: Does the CADD AI perform better at detecting diseases that appear early in life (Pediatric Onset) versus those that appear later (Adult Onset)?

# Authors
Moritz Christian Reischl, Saad Aldeen Mnowar, Emi Maliqi, Melissa Di Giovanni