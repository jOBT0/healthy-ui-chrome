import os, requests
from typing import List

FC_URL = "https://factchecktools.googleapis.com/v1alpha1/claims:search"
API_KEY = os.getenv("GOOGLE_API_KEY")

def fetch_claims(queries: List[str]) -> dict:
    if not API_KEY:
        raise RuntimeError("GOOGLE_API_KEY missing")
    out = {}
    for q in queries:
        params = {"query": q, "key": API_KEY, "pageSize": 10, "languageCode": "en-US"}
        resp = requests.get(FC_URL, params=params, timeout=20).json()
        out[q] = resp.get("claims", [])
    return out
