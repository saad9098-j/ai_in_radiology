# AI and medicine
**How does AI peformance for detection of human illness differ across patient subgroups and influence the overall diagnostic process?**

## Concepts
1. AI-assistance: AI predicts illness which the radiologist may use for their own diagnosis
2. Human illness detectable by radiology, among others:  
3. Radiology utilizes images of scans to show bone structure (X-ray), tissues (MRI) and movement of organs (ultrasound) to detect signs of harmful elements
4. Patient subgroups: Socio-economic (gender, age, nationality, size, economic background) characteristics
5. Diagnostic performance: 5.1 Accuracy: Share of true and false positives, 5.2 Efficiency: Time for diagnosis

## Dataset
Variables:
1. with_ai: Indicator if radiologist had access to diagnosis by Artificial Intelligence
1. treatment: Was clinical history and AI provided?
3. pathology: Indicator if pathology was diagnosed (by whom?)
3. level: Position in pathology hierarchy => how do more specific pathologies influence outcome?
3. severity: Response to severity question
5. patient_id (dataset_patients includes age and gender of patient)
5.1: active_time: Time spent actively working on case (in seconds)

Interesting as well:
with_ch: Indicator if radiologist had access to clynical history
pathology: What 
round: Patient-case read within radiologist-session

https://www.nature.com/articles/s41597-025-05054-0

## Operationalization


## DQ1
How does AI assistance relate to the diagnostic accuracy of radiologists in detecting specific diseases among patient subgroups?

## DQ2

# Authors
Moritz Christian Reischl, Saad Aldeen Mnowar, Emi Maliqi, Melissa Di Giovanni