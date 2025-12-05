import os
import math
from typing import List, Dict, Any

import requests

GOOGLE_FACTCHECK_API_KEY = os.getenv("GOOGLE_FACTCHECK_API_KEY")


def check_claim_with_google(claim: str, timeout: int = 8) -> Dict[str, Any]:
    if not GOOGLE_FACTCHECK_API_KEY:
        return {"score": None, "confidence": 0.0, "source": "google_not_configured"}
    params = {"query": claim, "key": GOOGLE_FACTCHECK_API_KEY}
    try:
        resp = requests.get(
            "https://factchecktools.googleapis.com/v1alpha1/claims:search",
            params=params,
            timeout=timeout,
        )
        if resp.status_code != 200:
            return {"score": None, "confidence": 0.0, "source": "google_error"}
        data = resp.json()
        items = data.get("claims", []) or []
        if not items:
            return {"score": None, "confidence": 0.2, "source": "google_none"}
        best = items[0]
        textual = None
        for cr in best.get("claimReview", []) or []:
            textual = cr.get("textualRating") or textual
        if textual:
            t = textual.lower()
            mapping = {
                "true": 1.0, "mostly true": 0.9, "mostly-true": 0.9,
                "mixture": 0.6, "mostly false": 0.2, "mostly-false": 0.2,
                "false": 0.0
            }
            score = mapping.get(t, 0.5)
            return {"score": score, "confidence": 0.8, "source": "google"}
        return {"score": None, "confidence": 0.3, "source": "google_partial"}
    except Exception:
        return {"score": None, "confidence": 0.0, "source": "google_exception"}


def mock_check_claim(claim: str) -> Dict[str, Any]:
    h = abs(hash(claim)) % 1000
    score = (h % 100) / 100.0
    confidence = 0.45 + ((h // 100) % 55) / 100.0
    return {"score": score, "confidence": min(0.99, confidence), "source": "mock"}


def evaluate_claims(claims: List[str]) -> List[Dict[str, Any]]:
    results: List[Dict[str, Any]] = []
    for c in claims:
        if GOOGLE_FACTCHECK_API_KEY:
            r = check_claim_with_google(c)
        else:
            r = mock_check_claim(c)
        results.append({
            "claim": c,
            "score": r.get("score"),
            "confidence": r.get("confidence", 0.0),
            "source": r.get("source"),
        })
    return results


def compute_unified_video_score(claim_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not claim_results:
        return {"overall_score": None, "num_claims": 0}
    weighted_sum = 0.0
    total_weight = 0.0
    for cr in claim_results:
        score = cr.get("score")
        conf = float(cr.get("confidence") or 0.0)
        words = max(1, len(str(cr.get("claim", "")).split()))
        if score is None:
            score = 0.5
            conf *= 0.25
        weight = conf * math.sqrt(words)
        weighted_sum += score * weight
        total_weight += weight
    overall = (weighted_sum / total_weight) if total_weight > 0 else None
    return {"overall_score": overall, "num_claims": len(claim_results)}
