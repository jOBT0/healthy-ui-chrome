import csv
import json
import math
from pathlib import Path
from typing import Dict, List

import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from tqdm import tqdm  # progress bar

# ===== Config =====
MODEL_NAME = "roberta-large-mnli"
MAX_LENGTH = 384

# Hypotheses for each dimension
HYPOTHESES: Dict[str, List[str]] = {
    "sensitivity": [
        "This post seeks attention or social approval.",
        "The author is sensitive to social feedback like likes or followers.",
        "The text shows hurt from being ignored or unfollowed.",
    ],
    "worthlessness": [
        "This post expresses worthlessness or inferiority.",
        "The author feels behind peers or worse than others.",
        "The text shows negative self-evaluation triggered by social media.",
    ],
    "escapism": [
        "This post promotes escaping or avoiding real-life responsibilities.",
        "The author uses online spaces to hide weaknesses or avoid problems.",
        "The text frames disappearing as an easy escape from reality.",
    ],
}

class NLIScorer:
    def __init__(self, model_name: str = MODEL_NAME, device: str = None):
        # Load tokenizer and model
        self.tokenizer = AutoTokenizer.from_pretrained(model_name, use_fast=True)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
        # Select device
        if device is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"
        self.device = torch.device(device)
        self.model.to(self.device).eval()

        # Find index of the "entailment" label
        self.entail_idx = 2
        id2label = getattr(self.model.config, "id2label", None)
        if isinstance(id2label, dict):
            for i, name in id2label.items():
                if "entail" in str(name).lower():
                    self.entail_idx = int(i)
                    break

    @torch.inference_mode()
    def prob_entail(self, premise: str, hypothesis: str) -> float:
        """Return probability that hypothesis is entailed by premise."""
        inputs = self.tokenizer(
            premise, hypothesis, truncation=True, max_length=MAX_LENGTH, return_tensors="pt"
        ).to(self.device)
        logits = self.model(**inputs).logits[0]
        probs = torch.softmax(logits, dim=-1)
        p = float(probs[self.entail_idx].item())
        return 0.0 if math.isnan(p) else max(0.0, min(1.0, p))

# ===== Dimension scoring =====
def score_dimension(nli: NLIScorer, text: str, hyps: List[str]) -> float:
    """Average entailment probability over multiple hypotheses."""
    vals = [nli.prob_entail(text, h) for h in hyps]
    return sum(vals) / len(vals) if vals else 0.0

def score_post(nli: NLIScorer, text: str) -> Dict[str, float]:
    """Return scores for all three SMIDT dimensions."""
    return {k: score_dimension(nli, text, HYPOTHESES[k]) for k in ("sensitivity", "worthlessness", "escapism")}

# ===== Main process =====
def run_smidt_scoring(input_csv: str, output_csv: str):
    nli = NLIScorer(MODEL_NAME)
    with open(input_csv, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    results = []
    for r in tqdm(rows, desc="Scoring posts", unit="post"):
        text = (r.get("statement") or "").strip()
        if not text:
            continue
        dims = score_post(nli, text)
        results.append({"statement": text, **dims})

    # Save results
    with open(output_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["statement", "sensitivity", "worthlessness", "escapism"])
        writer.writeheader()
        writer.writerows(results)

if __name__ == "__main__":
    run_smidt_scoring(
        input_csv="sample_balanced_1200.csv",
        output_csv="scored_smidt.csv"
    )
