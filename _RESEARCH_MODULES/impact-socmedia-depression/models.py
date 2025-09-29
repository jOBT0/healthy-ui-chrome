import os
import pandas as pd
from sklearn.model_selection import cross_validate, train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from datetime import datetime

USE_RULE_CUES = True
FEATURE_FILE = "scored_smidt_with_rules.csv" if USE_RULE_CUES else "scored_smidt.csv"
LABELS_FILE = "labeled_overall.csv"
TEXT_COL = "statement"
TARGET_COL = "label"

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
output_dir = f"results_{'x9' if USE_RULE_CUES else 'x3'}_{timestamp}"
os.makedirs(output_dir, exist_ok=True)

scored_df = pd.read_csv(FEATURE_FILE)
labels_df = pd.read_csv(LABELS_FILE)
df = pd.merge(scored_df, labels_df[[TEXT_COL, TARGET_COL]], on=TEXT_COL, how="inner")

base_nli_cols = ["sensitivity", "worthlessness", "escapism"]
rule_cue_cols = [
    "emotional_attention", "validation_seeking",
    "social_comparison", "self_harm_score",
    "reality_avoidance", "social_withdrawal",
]
feature_cols = base_nli_cols + (rule_cue_cols if USE_RULE_CUES else [])
missing = [c for c in feature_cols if c not in df.columns]
if missing:
    raise KeyError(f"Missing expected feature columns: {missing}")

X = df[feature_cols].values
y = df[TARGET_COL].values

X_train, X_val, y_train, y_val = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

rf = RandomForestClassifier(n_estimators=100, random_state=42)
lr = LogisticRegression(multi_class="multinomial", solver="lbfgs", max_iter=1000, random_state=42)
models = {"RandomForest": rf, "LogisticRegression": lr}

for name, model in models.items():
    model_dir = os.path.join(output_dir, name)
    os.makedirs(model_dir, exist_ok=True)

    cv_results = cross_validate(
        model, X_train, y_train,
        cv=5,
        scoring=["accuracy", "precision_macro", "recall_macro", "f1_macro"]
    )
    pd.DataFrame(cv_results).to_csv(os.path.join(model_dir, "cv_results.csv"), index=False)

    model.fit(X_train, y_train)
    y_pred = model.predict(X_val)

    with open(os.path.join(model_dir, "validation_report.txt"), "w") as f:
        f.write(classification_report(y_val, y_pred))

    pd.DataFrame(confusion_matrix(y_val, y_pred), index=model.classes_, columns=model.classes_) \
        .to_csv(os.path.join(model_dir, "confusion_matrix.csv"))

    if hasattr(model, "feature_importances_"):
        pd.Series(model.feature_importances_, index=feature_cols) \
            .to_csv(os.path.join(model_dir, "feature_importances.csv"))
    elif hasattr(model, "coef_"):
        pd.DataFrame(model.coef_, columns=feature_cols, index=model.classes_) \
            .to_csv(os.path.join(model_dir, "feature_weights.csv"))
        pd.Series(model.intercept_, index=model.classes_) \
            .to_csv(os.path.join(model_dir, "intercepts.csv"))