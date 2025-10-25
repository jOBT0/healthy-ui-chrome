import os, requests

def send_to_scoring(model_url: str, payload: dict, timeout=10) -> dict:
    """
    Send extracted page data to external scoring model.
    Expected payload shape (example):
    {
      "subreddit": "r/example",
      "post": "text...",x
      "comments": ["c1", "c2"]
    }
    """
    if not isinstance(payload, dict):
      raise ValueError("payload must be dict")
    resp = requests.post(model_url, json=payload, timeout=timeout)
    resp.raise_for_status()
    return resp.json()
