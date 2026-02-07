# Research question
## How does AI(-assistance) influence the diagnostic performance of detecting pathologies using radiology?

## Concepts
### AI in radiology
* **influence**: show correlation between diagnoses of AI and of radiologists ??
* **AI(-assistance)**: The radiologist may use the AI predictions as part of their information environment for their own diagnosis. 
* **Radiology** utilizes breast scans for visualizing bone structure (X-ray) to detect pathologies
* **Diagnostic performance**:
   * Accuracy: Share of false positives and negatives 
   * Efficiency: Time for diagnosis
* **Pathologies** are illnesses that impede the physical health of the human body.
<!-- ### AI in genomics
* **ClinVar** is the massive database where doctors and labs have deposited their findings for over a decade. It documents how many times a specific variant has been seen, and what the medical consensus is on its effect.
* **CADD** is the AI model (specifically, the Support Vector Machine) that combines over 60 evolutionary and genomic features. It was trained to distinguish between evolutionary survivors and evolutionary losers. -->
## Datasets & APIs
### Radiology study: ([source](https://www.nature.com/articles/s41597-025-05054-0)) ; the AI used is CheXpert. CheXpert is a deep learning algorithm trained on 224,316 chest radiographs of 65,240 patients and uses only the X-ray image to predict the prevalence of fourteen thoracic pathologies. The dataset contains:
* *uid_clean*: id of the radiologist
* *patient_id*: id of the patient (needed to link both datasets)
* *pathology*
* *design*: design of the study defines the environment under which the radiologists worked (the order of the given information and the time intervall between sessions)
* *treatment*: information environment, i.e. whether clinical history and/or AI were provided
* *probability*: reported by radiologist on interface slider
* *alg_pred*: AI prediction
* *gt_average_all*: the average of probabilities provided from ground truth radiologists

![dataset](data exploration/dataset images/dataset_study.png)
<!--* Plan B: genomics:
  * BRCA1 gene (breast cancer): https://www.ncbi.nlm.nih.gov/clinvar/?term=%22BRCA1%22%5BGENE%5D&redir=gene
  * SCN1A gene (epilepsy gene): 
  * HFE gene (Iron Overload gene): 
  * https://cadd.gs.washington.edu/api but might also use https://myvariant.info/ as an integrator -->



### Patients profiles: ([source](https://www.nature.com/articles/s41597-025-05054-0)) the dataset contains:
* *patient_id*
* *age*
* *gender*
* *symptoms*  

![dataset](data exploration/dataset images/dataset_patients.png)

# Operationalization
* '**AI(-assistance)**' --> 'treatment', depending on the dq either NAI or AI
* '**influence**' --> 'probability' vs. 'gt_average_all' (is the probability of radiologist closer to ground truth with or without assistance)
* '**Diagnostic performance**' --> 'active_time' and 'probability'
* '**Radiology**' --> 'pathology' (The study focuses on thoracic pathologies (chest X-rays), as indicated by the CheXpert algorithm description)
## DQ1: Are AI predictions more accurate than radiologist diagnostic performance without AI assistance?
* steps
* to
* answer
* the
* DQ1

## DQ2: Does AI-assistance improve radiologist diagnostic performance?
* steps
* to
* answer
* the
* DQ1

## DQ3: How does age impact diagnostic performance of radiologists without AI, with AI-assistance and AI?
* steps
* to
* answer
* the
* DQ1

## DQ4: (Melissa) How does AI diagnostic accuracy vary across gender subgroups compared to radiologists?
* steps
* to
* answer
* the
* DQ1

## Potential other DQs: 
- How does AI influence diagnostic performance under different circumstances?
- How do pathology characteristics influence diagnostic performance?
- How does the pre-trained evolutionary AI score (CADD score) relate to real-world clinical pathogenicity in BRCA1 genetic variants?
- Does the CADD AI perform better at detecting diseases that appear early in life (Pediatric Onset) versus those that appear later (Adult Onset)?

# Authors
Moritz Christian Reischl, Saad Aldeen Mnowar, Emi Maliqi, Melissa Di Giovanni