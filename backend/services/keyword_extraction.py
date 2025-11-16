"""
Simple keyword extraction from YouTube video metadata.
Extracts relevant keywords from video title and description for fact-checking.
"""
import re
from typing import List


def extract_video_id(url_or_id: str) -> str:
    """
    Extract YouTube video ID from URL or return the ID if already provided.
    
    Supports formats:
    - https://www.youtube.com/watch?v=VIDEO_ID
    - https://youtu.be/VIDEO_ID
    - https://www.youtube.com/shorts/VIDEO_ID
    - VIDEO_ID (if already just an ID)
    """
    # If it's already just an ID (11 characters, alphanumeric)
    if len(url_or_id) == 11 and url_or_id.replace('-', '').replace('_', '').isalnum():
        return url_or_id
    
    # Extract from various URL formats
    patterns = [
        r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/shorts\/)([a-zA-Z0-9_-]{11})',
        r'^([a-zA-Z0-9_-]{11})$'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url_or_id)
        if match:
            return match.group(1)
    
    raise ValueError(f"Could not extract video ID from: {url_or_id}")


def extract_claims(title: str, description: str = "", transcript: str = "", max_claims: int = 5) -> List[str]:
    """
    Extract meaningful claims/phrases from video content for fact-checking.
    
    Strategy:
    1. Use the full title as a claim (titles often contain claims)
    2. Extract key sentences from description
    3. Optionally extract key sentences from transcript
    4. Prioritize longer, more complete phrases over single words
    
    Args:
        title: Video title
        description: Video description (optional)
        transcript: Video transcript text (optional)
        max_claims: Maximum number of claims to return
        
    Returns:
        List of claim/phrase strings to fact-check
    """
    claims = []
    
    # 1. Title is often a claim itself - use it if it's substantial
    title_clean = title.strip()
    if len(title_clean) > 10:  # Only use if substantial
        claims.append(title_clean)
    
    # 2. Extract sentences from description
    if description:
        # Filter out promotional/social media text
        promotional_patterns = [
            r'subscribe', r'follow us', r'like and share', r'click here',
            r'visit our', r'check out', r'watch more', r'connect with',
            r'facebook', r'twitter', r'instagram', r'website', r'http'
        ]
        
        # Split description into sentences
        desc_sentences = re.split(r'[.!?]+\s+', description)
        # Filter for meaningful sentences (at least 20 chars, not just URLs/links)
        for sentence in desc_sentences:
            sentence = sentence.strip()
            sentence_lower = sentence.lower()
            
            # Skip promotional text
            is_promotional = any(re.search(pattern, sentence_lower) for pattern in promotional_patterns)
            
            # Skip if too short, is mostly a URL, is promotional, or is just whitespace
            if (len(sentence) >= 20 and 
                not re.match(r'^https?://', sentence) and
                not sentence.startswith('http') and
                not is_promotional and
                len(sentence.split()) >= 5):  # At least 5 words
                claims.append(sentence)
    
    # 3. Extract sentences from transcript if available
    if transcript:
        # Split transcript into sentences
        transcript_sentences = re.split(r'[.!?]+\s+', transcript)
        # Get longer, more substantial sentences (likely to contain claims)
        for sentence in transcript_sentences:
            sentence = sentence.strip()
            if (len(sentence) >= 30 and  # Longer threshold for transcript
                len(sentence.split()) >= 8):  # At least 8 words
                claims.append(sentence)
    
    # 4. If we don't have enough claims, extract key phrases from title/description
    if len(claims) < max_claims:
        # Extract noun phrases or quoted text from title
        # Look for quoted text (often claims)
        quoted = re.findall(r'"([^"]+)"', title + " " + description)
        for quote in quoted:
            if len(quote) >= 15 and quote not in claims:
                claims.append(quote)
        
        # Extract longer phrases from title (3-5 word phrases)
        title_words = title.split()
        if len(title_words) >= 3:
            # Take the core phrase (skip first word if it's "Video:" or similar)
            start_idx = 0
            if len(title_words) > 0 and title_words[0].lower() in ['video', 'watch', 'new', 'breaking']:
                start_idx = 1
            if len(title_words) - start_idx >= 3:
                phrase = ' '.join(title_words[start_idx:start_idx + min(6, len(title_words) - start_idx)])
                if phrase not in claims and len(phrase) >= 15:
                    claims.append(phrase)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_claims = []
    for claim in claims:
        claim_lower = claim.lower()
        if claim_lower not in seen and len(claim) >= 10:  # Minimum length
            seen.add(claim_lower)
            unique_claims.append(claim)
    
    # Return top claims, prioritizing longer ones
    unique_claims.sort(key=lambda x: len(x), reverse=True)
    
    return unique_claims[:max_claims]

