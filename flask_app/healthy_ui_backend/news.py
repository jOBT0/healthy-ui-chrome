import os, json
from typing import List
from newsapi import NewsApiClient

NEWS_KEY = os.getenv("NEWS_API_KEY")
api = NewsApiClient(api_key=NEWS_KEY) if NEWS_KEY else None

def fetch_headlines(queries: List[str]) -> dict:
    if not api:
        raise RuntimeError("NEWS_API_KEY missing")
    result = {}
    for q in queries:
        resp = api.get_top_headlines(q=q, language="en", page_size=10)
        result[q] = resp["articles"]
    return result
