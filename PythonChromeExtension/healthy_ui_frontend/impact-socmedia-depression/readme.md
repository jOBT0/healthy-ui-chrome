# Detecting unhealthy venues on social media project

This project implements a pipeline for detecting unhealthy depression-related venues on Reddit, based on the **SMIDT framework** — Sensitivity, Worthlessness, and Escapism.

## Project Structure

- `label_csv.py` — Assigns Low/Medium/High risk labels using OpenAI's LLM and a SMIDT-based rubric.
- `score_csv.py` — Scores each statement on the three SMIDT dimensions using RoBERTa-large-MNLI.
- `add_rule_cues.py` — *(Optional)* Adds six rule-based cues aligned with SMIDT dimensions.
- `models_with_rules.py` — Trains Logistic Regression and Random Forest classifiers using NLI-only (x3) or hybrid (x9) features.
- `sample_balanced_1200.csv` — Balanced dataset used for experiments.  
- `labeled_overall.csv` — LLM-labeled dataset.  
- `scored_smidt.csv` — NLI-based dimension scores.  
- `scored_smidt_with_rules.csv` — Hybrid features (NLI + rules).  

## How to Run

### 1. Prepare Data

### 2. Label Data Using LLM
```bash
python label_csv.py
```
→ Generates `labeled_overall.csv` with SMIDT-based overall risk labels.

### 3. Score Dimensions with NLI
```bash
python score_csv.py
```
→ Generates `scored_smidt.csv` with scores for Sensitivity, Worthlessness, and Escapism.

### 4. (Optional) Add Rule-Based Cues
```bash
python add_rule_cues.py
```
→ Produces `scored_smidt_with_rules.csv` with six additional rule-based features.

### 5. Train and Evaluate Classifiers
```bash
python models_with_rules.py
```
→ Trains classifiers on either x3 (NLI-only) or x9 (NLI + Rule-Based) features.  
→ Prints validation metrics and confusion matrices.

## Output Files

- `labeled_overall.csv` — LLM-labeled risk categories.
- `scored_smidt.csv` — NLI scores per SMIDT dimension.
- `scored_smidt_with_rules.csv` — Combined NLI + rule-based features.
- Console output — Accuracy, precision, recall, F1-score, and confusion matrices.

## Notes

- The labeling step uses OpenAI’s API — ensure your key is set in the `.env` file.  
- The scoring step uses the HuggingFace model: `roberta-large-mnli`.  
- Designed for modular extension or integration with browser-based tools.
