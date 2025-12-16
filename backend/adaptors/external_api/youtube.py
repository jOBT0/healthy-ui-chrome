import os, json, itertools
from typing import List
from googleapiclient.discovery import build
from youtube_transcript_api import (
    YouTubeTranscriptApi,
    TranscriptsDisabled,
    NoTranscriptFound,
)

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
        resp = YT.videos().list(
            part="id,snippet,contentDetails,statistics",
            id=",".join(chunk),
        ).execute()
        info.extend(resp["items"])
    return {"videos": info}


def fetch_replayed(video_ids: List[str]) -> dict:
    return {"videos": [{"id": vid, "replayed": False} for vid in video_ids]}


def _fetch_single_transcript(video_id: str):
    try:
        return YouTubeTranscriptApi.get_transcript(video_id)
    except Exception:
        pass

    try:
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)

        # Prefer English
        for lang in ["en", "en-US", "en-GB"]:
            try:
                return transcript_list.find_manually_created_transcript([lang]).fetch()
            except Exception:
                pass
            try:
                return transcript_list.find_generated_transcript([lang]).fetch()
            except Exception:
                pass

        # Absolute fallback: first available transcript
        for t in transcript_list:
            return t.fetch()

    except Exception as e:
        return {"error": str(e)}

    return {"error": "No transcript available"}



def fetch_relevant_transcript(video_ids: List[str]) -> dict:
    transcripts: dict = {}
    for vid in video_ids:
        transcripts[vid] = _fetch_single_transcript(vid)
    return transcripts
