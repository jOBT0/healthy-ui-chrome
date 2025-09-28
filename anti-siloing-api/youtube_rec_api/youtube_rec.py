#!/usr/bin/env python3
"""
YouTube Recommendation API - Bias Analysis Module
Provides functions for analyzing YouTube videos for political bias.
"""

import os
import sys
import re
import json
import random
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import logging

# Import our modules
from model.youtube_bias_classifier import YouTubeBiasClassifier, BiasDirection
from YoutubeBiasAnalyzer import YouTubeBiasAnalyzer

# YouTube processing libraries
try:
    import yt_dlp
    from youtube_transcript_api import YouTubeTranscriptApi
    YOUTUBE_AVAILABLE = True
except ImportError:
    YOUTUBE_AVAILABLE = False
    print("Warning: YouTube libraries not available. Install with: pip install yt-dlp youtube-transcript-api")

# YouTube API
try:
    from googleapiclient.discovery import build
    YOUTUBE_API_AVAILABLE = True
except ImportError:
    YOUTUBE_API_AVAILABLE = False
    print("Warning: YouTube API not available. Install with: pip install google-api-python-client")

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def analyze_bias(url: str, save_to_kb: bool = True, confidence_threshold: float = 0.6) -> Dict:
    """
    Main function to analyze bias of a YouTube video.
    
    Args:
        url: YouTube video URL
        save_to_kb: Whether to save results to knowledge base
        confidence_threshold: Minimum confidence threshold for accepting results
        
    Returns:
        Dictionary with analysis results
    """
    try:
        analyzer = YouTubeBiasAnalyzer(confidence_threshold=confidence_threshold)
        result = analyzer.analyze_bias(url, save_to_kb)
        
        # Check if result is a string (error message)
        if isinstance(result, str):
            return {'error': result}
        
        return result
    except Exception as e:
        logger.error(f"❌ Error in analyze_bias: {e}")
        return {'error': f'Analysis failed: {str(e)}'}

def generate_recommendations(url: str) -> Dict:
    """
    Generate recommendations for a YouTube video.
    
    Args:
        url: YouTube video URL
        
    Returns:
        Dictionary with analysis results and recommendations
    """
    # First analyze the video
    try:
        result = analyze_bias(url, save_to_kb=True)
        
        # Check if result is a string (error message)
        if isinstance(result, str):
            return {
                'error': result,
                'recommendations': []
            }
        
        if 'error' in result:
            return {
                'error': result['error'],
                'recommendations': []
            }
    except Exception as e:
        logger.error(f"❌ Error analyzing video: {e}")
        return {
            'error': f'Analysis failed: {str(e)}',
            'recommendations': []
        }
    
    # Extract bias information
    bias_prediction = result.get('bias_prediction', {})
    predicted_bias = bias_prediction.get('predicted_bias', 'unknown')
    confidence = bias_prediction.get('confidence', 0.0)
    video_info = result.get('video_info', {})
    
    # Extract keywords from title, description, and categories
    keywords = extract_keywords(video_info)
    
    print(f"Extracted keywords: {keywords}")
    
    # Search for opposing videos based on bias and keywords
    recommendations = search_opposing_videos(predicted_bias, keywords, video_info)
    
    print(recommendations)
    return {
        'bias_prediction': bias_prediction,
        'video_info': video_info,
        'keywords': keywords,
        'recommendations': recommendations
    }

def extract_keywords(video_info: Dict) -> List[str]:
    """
    Extract keywords from video title, description, and categories.
    Prioritizes title keywords and includes most common non-source-related keywords from description and categories.
    
    Args:
        video_info: Dictionary containing video information
        
    Returns:
        List of top relevant keywords
    """
    import re
    from collections import Counter
    
    # Get text content
    title = video_info.get('title', '')
    description = video_info.get('description', '')
    categories = video_info.get('categories', [])
    channel_name = video_info.get('uploader', '')
    
    # Get channel-related keywords to exclude
    channel_keywords = get_channel_keywords(channel_name)
    
    # Remove common stop words
    stop_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by',
        'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did',
        'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those',
        'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'http', 'https', 'www', 'com', 'us', 'them',
        'my', 'your', 'his', 'her', 'its', 'our', 'their', 'mine', 'yours', 'his', 'hers', 'ours', 'theirs',
        'what', 'when', 'where', 'why', 'how', 'who', 'which', 'whom', 'whose',
        'if', 'then', 'else', 'while', 'for', 'against', 'between', 'among', 'through', 'during',
        'before', 'after', 'above', 'below', 'up', 'down', 'out', 'off', 'over', 'under',
        'again', 'further', 'then', 'once', 'here', 'there', 'when', 'where', 'why', 'how',
        'all', 'any', 'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such',
        'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very',
        's', 't', 'can', 'will', 'just', 'don', 'should', 'now', 'd', 'll', 'm', 'o', 're', 've', 'y', 'ain', 'aren', 'couldn', 'didn', 'doesn', 'hadn', 'hasn', 'haven', 'isn', 'ma', 'mightn', 'mustn', 'needn', 'shan', 'shouldn', 'wasn', 'weren', 'won', 'wouldn'
    }
    
    # Extract title keywords (highest priority)
    title_words = []
    for word in re.findall(r'\b\w{6,}\b', title.lower()):
        if word not in stop_words and not is_channel_related(word, channel_keywords):
            title_words.append(word)
    
    # Extract description keywords
    desc_words = []
    for word in re.findall(r'\b\w{6,}\b', description.lower()):
        if word not in stop_words and not is_channel_related(word, channel_keywords):
            desc_words.append(word)
    
    # Extract category keywords
    category_text = ""
    if isinstance(categories, list):
        category_text = " ".join(categories)
    elif isinstance(categories, str):
        category_text = categories
    
    category_words = []
    for word in re.findall(r'\b\w{4,}\b', category_text.lower()):
        if word not in stop_words and not is_channel_related(word, channel_keywords):
            category_words.append(word)
    
    # Combine all keywords with different weights
    all_keywords = []
    
    # Add title keywords (highest weight - appear multiple times)
    all_keywords.extend(title_words * 3)  # Give title words 3x weight
    
    # Add description keywords
    all_keywords.extend(desc_words)
    
    # Add category keywords
    all_keywords.extend(category_words)
    
    # Count frequencies
    word_counts = Counter(all_keywords)
    
    # Get top 5 most frequent keywords
    top_keywords = [word for word, count in word_counts.most_common(5)]
    
    return top_keywords

def get_channel_keywords(channel_name: str) -> set:
    """
    Extract keywords from channel name that should be excluded from content keywords.
    
    Args:
        channel_name: Name of the YouTube channel
        
    Returns:
        Set of channel-related keywords to exclude
    """
    if not channel_name:
        return set()
    
    # Clean channel name
    channel_clean = re.sub(r'[^\w\s]', ' ', channel_name.lower())
    channel_words = set(channel_clean.split())
    
    # Common news/media terms that might appear in channel names
    news_terms = {
        'news', 'network', 'channel', 'tv', 'television', 'media', 'broadcasting',
        'official', 'verified', 'channel', 'online', 'digital', 'web', 'website',
        'inc', 'llc', 'corporation', 'company', 'network', 'station', 'radio',
        'press', 'times', 'post', 'journal', 'tribune', 'herald', 'gazette',
        'fox', 'cnn', 'msnbc', 'abc', 'cbs', 'nbc', 'bbc', 'reuters', 'ap',
        'associated', 'press', 'bloomberg', 'cnbc', 'al', 'jazeera', 'rt',
        'newsmax', 'oann', 'one', 'america', 'news', 'network'
    }
    
    # Add channel words and news terms
    exclude_keywords = channel_words.union(news_terms)
    
    # Remove very short words
    exclude_keywords = {word for word in exclude_keywords if len(word) > 2}
    
    return exclude_keywords

def is_channel_related(word: str, channel_keywords: set) -> bool:
    """
    Check if a word is related to the channel name (exact match or partial match).
    
    Args:
        word: Word to check
        channel_keywords: Set of channel-related keywords
        
    Returns:
        True if the word should be excluded
    """
    word_lower = word.lower()
    
    # Check exact match
    if word_lower in channel_keywords:
        return True
    
    # Check if word contains any channel keyword (for cases like "rebelnewsonline" containing "rebel")
    for channel_word in channel_keywords:
        if len(channel_word) > 3 and channel_word in word_lower:
            return True
    
    # Check if any channel keyword contains this word (for cases like "news" in "rebelnews")
    for channel_word in channel_keywords:
        if len(word) > 3 and word_lower in channel_word:
            return True
    
    return False

def search_opposing_videos(predicted_bias: str, keywords: List[str], video_info: Dict) -> List[Dict]:
    """
    Search for videos with opposing bias using YouTube API.
    
    Args:
        predicted_bias: The predicted bias of the original video
        keywords: List of keywords to search for
        video_info: Original video information
        
    Returns:
        List of recommended videos with URLs and metadata
    """
    if not YOUTUBE_API_AVAILABLE:
        logger.warning("YouTube API not available. Cannot search for opposing videos.")
        logger.info("To enable YouTube API search, install: pip install google-api-python-client")
        logger.info("Then set your YouTube API key: export YOUTUBE_API_KEY='your_api_key_here'")
        return []
    
    # Get opposing bias sources
    opposing_sources = get_opposing_sources(predicted_bias)
    
    if not opposing_sources:
        logger.warning(f"No opposing sources found for bias: {predicted_bias}")
        return []
    
    # Debug: Print opposing sources
    logger.info(f"Found {len(opposing_sources)} opposing sources: {[s['name'] for s in opposing_sources]}")
    
    # Get original channel name to exclude
    original_channel = video_info.get('uploader', '')
    
    # Build search query from keywords
    search_query = " ".join(keywords[:5])  # Use top 5 keywords
    
    # Debug: Print search query
    logger.info(f"Base search query: {search_query}")
    
    recommendations = []
    
    try:
        # Initialize YouTube API client
        youtube = build('youtube', 'v3', developerKey=get_youtube_api_key())
        
        # Try each opposing source one by one until we have enough results
        for source in opposing_sources:
            # Search for videos from this opposing source with the keywords
            source_query = f"{source['name']} {search_query}"
            
            # Debug: Print source query
            logger.info(f"Searching with query: {source_query}")
            
            search_response = youtube.search().list(
                q=source_query,
                part='id,snippet',
                maxResults=5,  # Get up to 5 results per source
                type='video',
                order='relevance',
                publishedAfter='2023-01-01T00:00:00Z'  # Recent videos only
            ).execute()
            
            source_recommendations = []
            
            for item in search_response.get('items', []):
                video_id = item['id']['videoId']
                video_url = f"https://www.youtube.com/watch?v={video_id}"
                channel_title = item['snippet'].get('channelTitle', '')
                
                # Skip if it's from the same channel as the original video
                if channel_title.lower() == original_channel.lower():
                    continue
                
                # Get additional video details
                video_details = youtube.videos().list(
                    part='statistics,snippet',
                    id=video_id
                ).execute()
                
                if video_details.get('items'):
                    video_data = video_details['items'][0]
                    snippet = video_data['snippet']
                    
                    recommendation = {
                        'video_id': video_id,
                        'url': video_url,
                        'title': snippet.get('title', ''),
                        'channel_name': snippet.get('channelTitle', '')
                    }
                    
                    source_recommendations.append(recommendation)
            
            # Add results from this source
            if source_recommendations:
                recommendations.extend(source_recommendations)
                logger.info(f"Found {len(source_recommendations)} videos from {source['name']}")
                
                # Stop when we have enough recommendations (at least 5)
                if len(recommendations) >= 5:
                    logger.info(f"Collected {len(recommendations)} total recommendations, stopping search.")
                    break
            else:
                logger.info(f"No results from {source['name']}, trying next source...")
        
        # Return recommendations (up to 10 total)
        return recommendations[:10]
        
    except Exception as e:
        logger.error(f"Error searching YouTube API: {e}")
        
        return []

def get_opposing_sources(predicted_bias: str) -> List[Dict]:
    """
    Get opposing news sources based on predicted bias.
    
    Args:
        predicted_bias: The predicted bias direction
        
    Returns:
        List of opposing sources with bias info
    """
    # Load source database
    source_db_path = os.path.join(os.path.dirname(__file__), 'db', 'source_database.json')
    
    try:
        with open(source_db_path, 'r') as f:
            data = json.load(f)
    except FileNotFoundError:
        logger.warning("Source database not found. Using default sources.")
        return _get_default_opposing_sources(predicted_bias)
    
    # Extract sources from the database structure
    if isinstance(data, dict) and 'sources' in data:
        sources = data['sources']
    else:
        logger.warning("Source database is not in expected format. Using default sources.")
        return _get_default_opposing_sources(predicted_bias)
    
    opposing_sources = []
    
    # Convert dictionary format to list format
    for source_name, source_data in sources.items():
        if isinstance(source_data, dict):
            # Add the source name to the data
            source_info = {
                'name': source_name,
                'bias': source_data.get('bias', 'unknown'),
                'confidence': source_data.get('confidence', 0.0),
                'count': source_data.get('count', 0),
                'score': source_data.get('score', 0.0)
            }
            
            # Filter based on predicted bias
            if predicted_bias == 'left':
                # For left-leaning content, recommend center and right sources
                if source_info['bias'] in ['center', 'right'] and source_info['confidence'] > 0.7:
                    opposing_sources.append(source_info)
            
            elif predicted_bias == 'right':
                # For right-leaning content, recommend center and left sources
                if source_info['bias'] in ['center', 'left'] and source_info['confidence'] > 0.7:
                    opposing_sources.append(source_info)
            
            else:
                # For center or unknown bias, recommend diverse sources
                if source_info['confidence'] > 0.7:
                    opposing_sources.append(source_info)
    
    # Sort by confidence and count
    opposing_sources.sort(key=lambda x: (x.get('confidence', 0), x.get('count', 0)), reverse=True)
    
    return opposing_sources[:10]  # Return top 10 sources


def _get_default_opposing_sources(predicted_bias: str) -> List[Dict]:
    """
    Default opposing sources when database is not available.
    
    Args:
        predicted_bias: The predicted bias direction
        
    Returns:
        List of default opposing sources
    """
    default_sources = {
        'left': [
            {'name': 'Fox News', 'bias': 'right', 'confidence': 0.9, 'count': 1000},
            {'name': 'Wall Street Journal', 'bias': 'right', 'confidence': 0.8, 'count': 800},
            {'name': 'Reuters', 'bias': 'center', 'confidence': 0.9, 'count': 1200},
            {'name': 'Associated Press', 'bias': 'center', 'confidence': 0.9, 'count': 1100},
            {'name': 'BBC News', 'bias': 'center', 'confidence': 0.8, 'count': 900}
        ],
        'right': [
            {'name': 'CNN', 'bias': 'left', 'confidence': 0.8, 'count': 1000},
            {'name': 'MSNBC', 'bias': 'left', 'confidence': 0.9, 'count': 800},
            {'name': 'Reuters', 'bias': 'center', 'confidence': 0.9, 'count': 1200},
            {'name': 'Associated Press', 'bias': 'center', 'confidence': 0.9, 'count': 1100},
            {'name': 'BBC News', 'bias': 'center', 'confidence': 0.8, 'count': 900}
        ],
        'center': [
            {'name': 'CNN', 'bias': 'left', 'confidence': 0.8, 'count': 1000},
            {'name': 'Fox News', 'bias': 'right', 'confidence': 0.9, 'count': 1000},
            {'name': 'Reuters', 'bias': 'center', 'confidence': 0.9, 'count': 1200},
            {'name': 'Associated Press', 'bias': 'center', 'confidence': 0.9, 'count': 1100},
            {'name': 'BBC News', 'bias': 'center', 'confidence': 0.8, 'count': 900}
        ]
    }
    
    return default_sources.get(predicted_bias, default_sources['center'])


def get_youtube_api_key() -> str:
    """
    Get YouTube API key from environment variable.
    
    Returns:
        YouTube API key
    """
    api_key = os.getenv('YOUTUBE_API_KEY')
    if not api_key:
        logger.warning("YOUTUBE_API_KEY environment variable not set")
        return ""
    return api_key




