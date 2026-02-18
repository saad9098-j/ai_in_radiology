# AI-Assistance in Radiology

## Introduction

### Motivation: 

Artificial intelligence (AI) is increasingly used in medical diagnosis because it can process large amounts of clinical and imaging data. In several medical domains, AI systems are already used in real clinical practice. At the same time, this development raises important questions about accuracy, safety, and whether we can trust them in medical decision-making.

Radiology provides an ideal domain for studying these questions. It is already highly digitized, and large, well-labeled imaging datasets are available (e.g., public repositories such as Kaggle). Diagnostic errors in radiology can have direct clinical consequences, making accuracy particularly critical.

However, most existing studies evaluate AI systems on their own rather than looking how humans and AI perform together. This creates an important research gap: we still lack a clear understanding of how AI affects human diagnostic performance when used as a support tool.

### Research Question:

This project investigates:

How does AI-assistance influence the diagnostic performance of detecting pathologies (diseases) in radiology?

Specifically, we compare the following diagnostic methods:

- AI working alone
- Radiologists working alone
- Radiologists assisted by AI
- Radiologists using clinical history
- Radiologists combining AI and clinical history

We further analyze whether diagnostic performance remains consistent across patient age and gender groups. 

## Dataset and Variables

### Dataset:

The research team assembled the dataset by presenting the historical cases to the radiologists under a specific information environment. Each observation in the dataset is the prediction of one diagnostic method to one patient case's X-Ray and one specific pathology within an information environment. 

For our analysis, the dataset was preprocessed and reorganized to suit the needs of our research questions. 

The most important variables in the study dataset are:
- Binary ground truth: This is the prediction of 10 board-certified radiologists
- Diagnostic method: The source of the prediction 
- Prediction
In this dataset we see who reported the predition.

The additional patient dataset analyses across age and gender.

### Variables:

For our analysis, the main independent variable is the diagnostic method, meaning whether the prediction comes from AI alone, radiologists alone, etc. We also include age and gender as additional independent variables. Our dependent variable for answering the research question is diagnostic performance. In the data questions, the terms “accurate” and “perform” refer to this diagnostic performance, which we measure using accuracy based on the AUROC metric.

<table>
  <tr>
    <th>Independent Variables (IV)</th>
    <th>Description</th>
  </tr>
  <tr>
    <td>Diagnostic method</td>
    <td>Source of prediction (AI alone, radiologists alone, AI-assisted radiologists, etc.)</td>
  </tr>
  <tr>
    <td>Age</td>
    <td>Patient age group</td>
  </tr>
  <tr>
    <td>Gender</td>
    <td>Patient gender</td>
  </tr>

  <tr>
    <th>Dependent Variable (DV)</th>
    <th>Description</th>
  </tr>
  <tr>
    <td>Diagnostic performance</td>
    <td>Accuracy of predictions measured using AUROC</td>
  </tr>
</table>

<div style="display:flex; gap:20px;">
    <img src="./data exploration/dataset images/pivoted_dataset_study.png" width="48%">
    <img src="./data exploration/dataset images/dataset_patients.png" width="48%">
</div>

## Methods
### (AU)ROC: Probability of an existing pathology receiving a higher score than a non-existent pathology [2]
AUROC (Area under receiver operating characteristic) is calculated using the pROC library in R and the sklearn library in python. For the goal diagnostic method:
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
- Python version: 3.14.0
- R version: 4.5.1
- RStudio version: RStudio 2025.09.2+418
- Libraries:
    - R libraries: tidyverse, arrow, pROC (see the RMD for installation commands)
    - Python libraries: numpy, pandas, scikit-learn, matplotlib, pyarrow

### Execution
#### Preprocessed dataset: 
- The named of the columns where changed to more understandable names
- A new column (diagnostic_method) was inserted to simplify the source of the predictions (using long pivoting)
- The environment conditions were specified to one environment
- The resulting dataset was created as a parquet file for faster read and smaller size
To see the whole Preprocessing check [this RMarkdown](./ai_in_radiology/pivoting_dataset_study.Rmd)
#### DQ1: Does AI outperform radiologists?
1. Open the [Rmd file](./dq1/DQ1.Rmd)
2. Follow the steps or run the chunks
3. The knitted [html file](./dq1/DQ1.html) shows the outputs

Results:
the AI performed better than the radiologists with different conditions
<div style="display:flex; gap:20px;">
    <img src="./dq1/results/roc.png" width="48%">
    <img src="./dq1/results/barplot.png" width="48%">
</div>

#### DQ2: Do radiologist outperform themselves with AI?
1. Open the [Rmd file](./dq2/DQ2.Rmd)
2. Follow the steps or run the chunks
3. The knitted [html file](./dq2/DQ2.html) shows the outputs

Results:
The radiologists performed better with AI-Assistance
<div style="display:flex; gap:20px;">
    <img src="./dq2/results/roc.png" width="48%">
    <img src="./dq2/results/barplot.png" width="48%">
</div>

#### DQ3: Across patient genders, which radiological diagnostic method performs the most consistent (=least bias)?
1. Open and run the file [dq3_gender.py](./dq3_gender/dq3_gender.py)
2. The plots are stored in the [dq3_gender/results](./dq3_gender/results) folder. If your IDE supports it, e.g. PyCharm, they are shown in the Graph-window as well.

Results:

1. AI has the best performance for both male and female patients. At the same time, radiologists with AI have the lowest patient gender difference, i.e. bias. <div style="display:flex; gap:20px;">
    <img src="./dq3_gender/results/gender_diagnostic_methods_auroc.png" width="65%"> </div>
2. No diagnostic method shows significant bias across patient genders. The differences are likely random. <div style="display:flex; gap:20px;">
    <img src="./dq3_gender/results/gender_confidence_interval.png" width="65%"> </div>
3. The sample sizes underpin the validity of our findings. Even though there were many times more radiologist diagnoses than from AI, we did the significance tests only within the same diagnostic method, which all contain a mostly balanced and similarly skewed share of male to female patients, allowing for meaningful comparison. Additionally, the x-ray data was diagnosed fully by all three diagnostic methods, so the underlying data is structurally similar, and N is large even for the smallest sample (ai, female).

| diagnostic_method | female |  male | share_female | share_male |
|-------------------|-------:|------:|-------------:|-----------:|
| rad_only          |  75255 | 86820 |        0.464 |      0.536 |
| ai                |   1965 |  2265 |        0.465 |      0.535 |
| rad_ai            |  61605 | 74730 |        0.452 |      0.548 |

#### DQ4: Across patient age groups, which radiological diagnostic method performs the most consistent (=least bias)?
1. Open and run the file [dq4_age.py](./dq4_age/dq4_age.py)
2. The plots are stored in the [dq4_age/results](./dq4_age/results) folder. If your IDE supports it, e.g. PyCharm, they are shown in the Graph-window as well.

Results: 
- All diagnostic methods have similar (minor) bias across patient age groups.
<div style="display:flex; gap:20px;">
    <img src="./dq4_age/results/age_diagnostic_methods_auroc.png" width="85%"> 
</div>

- AI is the most consistently accurate (sd: 0.025, max_dif: 0.069). 
- Radiologists without AI-assistance are least consistent. They show the biggest difference between their best and least accurate patient age groups and a high standard deviation (sd: 0.027, max_dif: 0.091). 

| diagnostic_method | n_age_groups |  mean |    sd | max_diff |
|-------------------|-------------:|------:|------:|---------:|
| rad_only          |           8 | 0.869 | 0.027 |    0.091 |
| ai                |           8 | 0.925 | 0.025 |    0.069 |
| rad_ai            |           8 | 0.898 | 0.028 |    0.073 |


## Results
Overall, AI-assisted radiology improves accuracy without compromising fairness toward patients of different ages and genders.

Using AUROC as the primary accuracy metric, AI outperforms radiologists even when they have access to clinical history. Likewise, AI-assistance improves the accuracy of radiologists compared to those without AI-assistance. Segmental analyses by patient gender reveal no statistically significant performance difference. Across patient age groups, AI is more consistent than diagnostics both by human-only and AI-assisted radiologists.

## Discussion and Limitations
Taken together, these findings raise important questions regarding diagnostic decision-making and responsibility in clinical practice. While AI systems achieve higher average diagnostic accuracy than human radiologists, this does not automatically justify assigning them a primary diagnostic role. Responsibility for diagnostic errors remains a critical issue, particularly in cases where AI recommendations influence clinical decisions. At present, accountability largely rests with the human expert, underscoring the need for clearer ethical, legal, and regulatory frameworks governing the integration of AI into medical workflows.

Although no significant performance differences across patient gender or age were observed, these results should not be interpreted as evidence of comprehensive fairness. Bias may still exist along dimensions not examined in this study, such as ethnicity, skin tone, socioeconomic background, or differences in imaging equipment and acquisition protocols. Future studies should extend fairness analyses to these factors in order to better assess the robustness and generalizability of AI-assisted diagnostics.

Several limitations of this study must be acknowledged. First, the evaluation is restricted to a single AI model, which limits the extent to which the results can be generalized to other systems. Second, radiologists were treated as a homogeneous group, without accounting for individual differences in experience, specialization, or diagnostic skill. It is likely that some radiologists benefit more from AI assistance than others, and in certain cases unaided human performance may exceed AI-supported performance. In addition, the use of a restricted dataset introduces the possibility of selection bias, and relevant confounding variables may not be fully captured.

Given that AI systems are not error-free, the central challenge lies in designing effective forms of human–AI collaboration. Rather than pursuing full automation, future work should focus on identifying interaction strategies that enhance diagnostic reliability and patient safety. Promising approaches include AI as a second reader, AI as a first reader with mandatory human verification, or adaptive workflows that account for the experience level of the radiologist. Developing and evaluating such collaboration models will be essential for the responsible integration of AI into clinical practice.

## Bibliography
1. Moehring A, Kutwal M, Huang R, et al. A Dataset for Understanding Radiologist–Artificial Intelligence Collaboration. Sci Data. 2025;12:739. doi:10.1038/s41597-025-05054-0.
2. Fawcett T. An introduction to ROC analysis. Pattern Recognit Lett. 2006;27(8):861–874. doi:10.1016/j.patrec.2005.10.010.
3. Litjens, G. et al. (2017). A survey on deep learning in medical image analysis. Medical Image Analysis. url: https://doi.org/10.1016/j.media.2017.07.005
4. Rajpurkar, P. et al. (2022). Evaluating AI-enabled clinical decision support systems. Nature Medicine. doi:10.1007/s00103-025-04092-8 