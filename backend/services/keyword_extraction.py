"""
Simple keyword / claim extraction from YouTube video metadata and transcripts.
"""
from typing import List
import re

def extract_video_id(url_or_id: str) -> str:
    """
    Normalize a YouTube URL or ID into a video id.
    """
    if not url_or_id:
        return ""
    s = url_or_id.strip()
    m = re.search(r"(?:v=|\/youtu\.be\/|\/embed\/)([A-Za-z0-9_-]{11})", s)
    if m:
        return m.group(1)
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", s):
        return s
    return s

def extract_claims(transcript: str, max_claims: int = 50) -> List[str]:
    """
    Lightweight transcript -> claim extractor:
    - Split transcript into sentences.
    - Select sentences that look like factual claims (length, numbers, dates, entities).
    - Deduplicate and return up to max_claims.
    """
    if not transcript:
        return []

    sents = re.split(r'(?<=[\.\?\!])\s+|\n+', transcript.strip())
    candidates: List[str] = []
    seen = set()

    def is_candidate(sentence: str) -> bool:
        s = sentence.strip()
        if len(s.split()) < 4:  # ← lower from 6 to 4 to catch shorter claims
            return False
        # heuristics: has numbers/dates/percent OR proper nouns OR action verbs
        if re.search(r'\b\d{2,4}\b|\b\d+%|\b\d{1,3}(,\d{3})+\b', s):
            return True
        if re.search(r'\b(January|February|March|April|May|June|July|August|September|October|November|December)\b', s, flags=re.I):
            return True
        if re.search(r'\b[A-Z][a-z]{2,}\b', s):  # proper noun
            return True
        # NEW: include sentences with common claim verbs
        if re.search(r'\b(is|are|was|were|causes|creates|makes|proves|shows|claims|says|states)\b', s, flags=re.I):
            return True
        return False

    for sent in sents:
        s = sent.strip()
        if not s:
            continue
        key = s.lower()
        if key in seen:
            continue
        if is_candidate(s):
            seen.add(key)
            candidates.append(s)
        if len(candidates) >= max_claims:
            break

    if len(candidates) < max_claims:
        for sent in sents:
            s = sent.strip()
            if not s:
                continue
            key = s.lower()
            if key in seen:
                continue
            if len(s.split()) >= 6:
                seen.add(key)
                candidates.append(s)
            if len(candidates) >= max_claims:
                break

    return candidates[:max_claims]

# def extract_claims(title: str, description: str = "", transcript: str = "", max_claims: int = 5) -> List[str]:
#     """
#     Extract meaningful claims/phrases from video content for fact-checking.
    
#     Strategy:
#     1. Use the full title as a claim (titles often contain claims)
#     2. Extract key sentences from description
#     3. Optionally extract key sentences from transcript
#     4. Prioritize longer, more complete phrases over single words
    
#     Args:
#         title: Video title
#         description: Video description (optional)
#         transcript: Video transcript text (optional)
#         max_claims: Maximum number of claims to return
        
#     Returns:
#         List of claim/phrase strings to fact-check
#     """
#     claims = []
    
#     # 1. Title is often a claim itself - use it if it's substantial
#     title_clean = title.strip()
#     if len(title_clean) > 10:  # Only use if substantial
#         claims.append(title_clean)
    
#     # 2. Extract sentences from description
#     if description:
#         # Filter out promotional/social media text
#         promotional_patterns = [
#             r'subscribe', r'follow us', r'like and share', r'click here',
#             r'visit our', r'check out', r'watch more', r'connect with',
#             r'facebook', r'twitter', r'instagram', r'website', r'http'
#         ]
        
#         # Split description into sentences
#         desc_sentences = re.split(r'[.!?]+\s+', description)
#         # Filter for meaningful sentences (at least 20 chars, not just URLs/links)
#         for sentence in desc_sentences:
#             sentence = sentence.strip()
#             sentence_lower = sentence.lower()
            
#             # Skip promotional text
#             is_promotional = any(re.search(pattern, sentence_lower) for pattern in promotional_patterns)
            
#             # Skip if too short, is mostly a URL, is promotional, or is just whitespace
#             if (len(sentence) >= 20 and 
#                 not re.match(r'^https?://', sentence) and
#                 not sentence.startswith('http') and
#                 not is_promotional and
#                 len(sentence.split()) >= 5):  # At least 5 words
#                 claims.append(sentence)
    
#     # 3. Extract sentences from transcript if available
#     if transcript:
#         # Split transcript into sentences
#         transcript_sentences = re.split(r'[.!?]+\s+', transcript)
#         # Get longer, more substantial sentences (likely to contain claims)
#         for sentence in transcript_sentences:
#             sentence = sentence.strip()
#             if (len(sentence) >= 30 and  # Longer threshold for transcript
#                 len(sentence.split()) >= 8):  # At least 8 words
#                 claims.append(sentence)
    
#     # 4. If we don't have enough claims, extract key phrases from title/description
#     if len(claims) < max_claims:
#         # Extract noun phrases or quoted text from title
#         # Look for quoted text (often claims)
#         quoted = re.findall(r'"([^"]+)"', title + " " + description)
#         for quote in quoted:
#             if len(quote) >= 15 and quote not in claims:
#                 claims.append(quote)
        
#         # Extract longer phrases from title (3-5 word phrases)
#         title_words = title.split()
#         if len(title_words) >= 3:
#             # Take the core phrase (skip first word if it's "Video:" or similar)
#             start_idx = 0
#             if len(title_words) > 0 and title_words[0].lower() in ['video', 'watch', 'new', 'breaking']:
#                 start_idx = 1
#             if len(title_words) - start_idx >= 3:
#                 phrase = ' '.join(title_words[start_idx:start_idx + min(6, len(title_words) - start_idx)])
#                 if phrase not in claims and len(phrase) >= 15:
#                     claims.append(phrase)
    
#     # Remove duplicates while preserving order
#     seen = set()
#     unique_claims = []
#     for claim in claims:
#         claim_lower = claim.lower()
#         if claim_lower not in seen and len(claim) >= 10:  # Minimum length
#             seen.add(claim_lower)
#             unique_claims.append(claim)
    
#     # Return top claims, prioritizing longer ones
#     unique_claims.sort(key=lambda x: len(x), reverse=True)
    
#     return unique_claims[:max_claims]
