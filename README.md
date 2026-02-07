# AI(-assistance) in Radiology

## Motivation and Research Question
(responsible: Emi)

## Dataset and Variables
(responsible: Emi)

## Methods
### (AU)ROC: Probability of an existing pathology receiving a higher score than a non-existent pathology
AUROC (Area under receiver operating characteristic) is calculated using the pROC library in R and the ..... library in python. For the goal diagnostic method:
- We count over multiple thresholds:
    - True Positives (TP): high Predictions that are given to positive binary ground truths
    - False Positives (FP): high Predictions that are given to negative binary ground truths
    - True Negatives (TN): low Predictions that are given to negative binary ground truths
    - False negatives (FN): low Predictions that are given to positive binary ground truths
- We calculate the rates:
    - True Positive Rate (TPR) = TP/(TP + FN)
    - False Positive Rate (FPR) = FP/(FP + TN)
- After plotting each point as (FPR, TPR) we calculate the area under that curve and that is the Accuracy that measures the diagnostic Performance
- This is the Probability of the diagnostic Method giving the correct Predictions

## Reproducibility: How to run?
### Requirements
(responsible: Saad, Emi, Moritz)
- Python / R version: 4.5.1 / RStudio version: RStudio 2025.09.2+418
- Libraries (everyone adds here):
    - R Libraries: tidyverse, arrow, pROC (see the RMD for installation commands)

### Execution
#### Manipulated dataset: see [this](./ai_in_radiology/pivoting_dataset_study.Rmd)
#### DQ1: Does AI outperform radiologists?
1. open the [Rmd file](./dq1/DQ1.Rmd)
2. Follow the steps or run the chunks
3. The knitted [html file](./dq1/DQ1.html) shows the outputs

Results:
the AI performed better than the radiologists with different conditions
<div style="display:flex; gap:20px;">
    <img src="./dq1/results/roc.png" width="48%">
    <img src="./dq1/results/barplot.png" width="48%">
</div>

#### DQ2: Do radiologist outperform themselves with AI?
1. open the [Rmd file](./dq2/DQ2.Rmd)
2. Follow the steps or run the chunks
3. The knitted [html file](./dq2/DQ2.html) shows the outputs

Results:
The radiologists performed better with AI-Assistance
<div style="display:flex; gap:20px;">
    <img src="./dq2/results/roc.png" width="48%">
    <img src="./dq2/results/barplot.png" width="48%">
</div>

#### DQ3: Add question
(responsible Meli)
1. Which file to run?
2. What in-between steps are required until final plots are returned?
3. In which folder are the plots stored? e.g. dq3/results (not just outputted in IDE, because user may execute code on CLI or other IDE which doesn't show the results)

Results:
Show the plots and answer the DQ briefly

#### DQ4: Add question
(responsible Moritz)
1. Which file to run?
2. What in-between steps are required until final plots are returned?
3. In which folder are the plots stored? e.g. dq4/results (not just outputted in IDE, because user may execute code on CLI or other IDE which doesn't show the results)

Results:
Show the plots and answer the DQ briefly

## Discussion and Limitations
(responsible: Meli or Moritz)

## Results
(responsible: Moritz, Meli, Emi, Saad)
- Brief summary per DQ with focus on RQ (each author summarizes their own results)

## References
(responsible: Moritz)