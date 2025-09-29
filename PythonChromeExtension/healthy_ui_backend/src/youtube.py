import os, json, itertools
from typing import List
from googleapiclient.discovery import build
from youtube_transcript_api import YouTubeTranscriptApi

API_KEY = os.getenv("GOOGLE_API_KEY")
YT = build("youtube", "v3", developerKey=API_KEY) if API_KEY else None

def _chunks(lst, size):
    it = iter(lst)
    for first in it:
        yield list(itertools.chain([first], itertools.islice(it, size - 1)))

def fetch_details(video_ids: List[str]) -> dict:
    if not YT:
        raise RuntimeError("GOOGLE_API_KEY missing")
    info = []
    for chunk in _chunks(video_ids, 50):
        resp = YT.videos().list(id=",".join(chunk), part="snippet,statistics").execute()
        info.extend(resp["items"])
    return {"videos": info}

def fetch_replayed(video_ids: List[str]) -> dict:
    # 仅示例：YouTube API v3 暂无直接“most replayed”端点，可保留为空或用其他数据源
    return {"videos": [{ "id": vid, "replayed": False } for vid in video_ids]}

def fetch_relevant_transcript(video_ids: List[str]) -> dict:
    transcripts = {}
    for vid in video_ids:
        try:
            transcripts[vid] = YouTubeTranscriptApi.get_transcript(vid)
        except Exception as exc:
            transcripts[vid] = {"error": str(exc)}
    return transcripts
