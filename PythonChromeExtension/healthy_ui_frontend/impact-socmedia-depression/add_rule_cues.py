# add_rule_cues.py
# Append six rule-based cues (two per SMIDT dimension) to each row in scored_smidt.csv.
# Input : scored_smidt.csv  (must contain at least: 'statement', 'sensitivity', 'worthlessness', 'escapism')
# Output: scored_smidt_with_rules.csv (adds six cue columns and keeps everything else untouched)

import pandas as pd
from pathlib import Path

# Import six rule-based cue functions from your existing module:
#   Sensitivity: emotional_attention, validation_seeking
#   Worthlessness: social_comparison, self_harm_score
#   Escapism: reality_avoidance, social_withdrawal
from unhealthy_words_detector import (  # <- referenced implementation
    emotional_attention,
    validation_seeking,
    social_comparison,
    self_harm_score,
    reality_avoidance,
    social_withdrawal,
)

INPUT_PATH = "scored_smidt.csv"
OUTPUT_PATH = "scored_smidt_with_rules.csv"
TEXT_COL = "statement"

def compute_rule_cues(text: str) -> dict:
    """Compute six rule-based cues aligned to the three SMIDT dimensions."""
    return {
        # Sensitivity / Attention-Seeking
        "emotional_attention": emotional_attention(text),
        "validation_seeking":  validation_seeking(text),

        # Worthlessness
        "social_comparison":   social_comparison(text),
        "self_harm_score":     self_harm_score(text),

        # Escapism / Reality Avoidance
        "reality_avoidance":   reality_avoidance(text),
        "social_withdrawal":   social_withdrawal(text),
    }

def main():
    in_path = Path(INPUT_PATH)
    if not in_path.exists():
        raise FileNotFoundError(f"Input not found: {in_path.resolve()}")

    df = pd.read_csv(in_path)
    if TEXT_COL not in df.columns:
        raise KeyError(f"Column '{TEXT_COL}' not found in {INPUT_PATH}")

    # Vectorized row-wise computation of six cues
    cues_df = df[TEXT_COL].apply(compute_rule_cues).apply(pd.Series)

    # Non-destructive merge and save
    out = pd.concat([df, cues_df], axis=1)
    out.to_csv(OUTPUT_PATH, index=False)
    print(f"Wrote: {OUTPUT_PATH} (rows={len(out)}, cols={len(out.columns)})")

if __name__ == "__main__":
    main()
