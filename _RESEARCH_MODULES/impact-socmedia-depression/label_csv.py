import os
import csv
import json
import time
import random
from pathlib import Path
from typing import Optional, Dict
from concurrent.futures import ThreadPoolExecutor, as_completed

from dotenv import load_dotenv
import openai
from tqdm import tqdm

# Load API key
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

# Prompt template for overall risk classification
PROMPT_TEMPLATE = """You are an expert annotator for mental-health content analysis.
Read ONE social media post (no comments). Decide ONE overall risk label: "low", "medium", or "high".
Base your judgment ONLY on textual evidence related to THREE aspects:
  - sensitivity / attention seeking
  - worthlessness / inferiority / negative affect
  - escapism / reality avoidance

Be conservative: default to "low" unless explicit cues meet the criteria below. Do NOT infer unstated context.

-- Aspect cues --
sensitivity:
  - seeking attention/validation
  - caring about likes/followers; hurt by unfollow/unfriend
  - mood posts for attention
worthlessness:
  - negative self-judgment from social media
  - feeling inferior; disappointment in self
  - self-blame; categorical hopelessness
escapism:
  - using online spaces to hide weaknesses or avoid problems
  - preferring online to avoid responsibilities
  - explicit “escape”/“disappear” framing

-- Decision rubric --
low:
  - cues absent/mild; neutral tone; no acute crisis language
medium:
  - clear cue(s) in ≥1 aspect or multiple mild cues; no imminent self-harm
high:
  - explicit self-harm/plan/intent OR
  - severe hopelessness + avoidance with no protective signals OR
  - strong cues in ≥2 aspects dominating the post

-- Boundary rules --
  - judge only literal statements
  - protective/help-seeking may moderate severity but not override explicit self-harm

-- Output (JSON only) --
{
  "label": "low" | "medium" | "high",
  "reason": "1–2 sentences citing which aspects drove the decision."
}

Post:
{POST_TEXT}
"""

def _classify_once(text: str, model: str, max_retries: int = 5) -> Optional[Dict]:
    """Send one text to the LLM for classification and parse JSON output."""
    prompt = PROMPT_TEMPLATE.replace("{POST_TEXT}", text.strip())
    for attempt in range(max_retries):
        try:
            resp = openai.ChatCompletion.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
                max_tokens=500
            )
            data = json.loads(resp.choices[0].message["content"])
            return {
                "label": str(data["label"]).strip().lower(),
                "reason": str(data["reason"]).strip()
            }
        except Exception:
            if attempt == max_retries - 1:
                return None
            time.sleep(1 + random.random())

def label_csv(input_path: str,
              output_path: str,
              model: str = "gpt-4o-mini",
              max_workers: int = 8,
              resume: bool = True):
    """
    Batch label posts with overall risk level.
    If status is 'normal', label as low without LLM call.
    """
    tcol = "statement"
    inp, outp = Path(input_path), Path(output_path)
    with open(inp, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    # Load existing results if resuming
    done = {}
    if resume and outp.exists():
        with open(outp, newline="", encoding="utf-8") as rf:
            for r in csv.DictReader(rf):
                done[r[tcol]] = (r.get("label", ""), r.get("reason", ""))

    out_exists = outp.exists() and resume
    wf = open(outp, "a" if out_exists else "w", newline="", encoding="utf-8")
    writer = csv.DictWriter(wf, fieldnames=[tcol, "label", "reason"])
    if not out_exists:
        writer.writeheader()

    tasks = {}
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        for r in rows:
            text = (r.get(tcol) or "").strip()
            status = r.get("status", "").strip().lower()
            if not text or text in done:
                continue

            # Skip LLM for normal samples
            if status == "normal":
                writer.writerow({
                    tcol: text,
                    "label": "low",
                    "reason": "Normal dataset sample — automatically labeled as low risk."
                })
                continue

            # All other samples go to LLM
            tasks[ex.submit(_classify_once, text, model)] = text

        for fut in tqdm(as_completed(tasks), total=len(tasks), desc="Labeling", unit="post"):
            text = tasks[fut]
            res = fut.result()
            if res:
                writer.writerow({
                    tcol: text,
                    "label": res["label"],
                    "reason": res["reason"]
                })
            wf.flush()
    wf.close()

if __name__ == "__main__":
    label_csv(
        input_path="sample_balanced_1200.csv",
        output_path="labeled_overall.csv",
        model="gpt-4o-mini",
        max_workers=8,
        resume=True
    )