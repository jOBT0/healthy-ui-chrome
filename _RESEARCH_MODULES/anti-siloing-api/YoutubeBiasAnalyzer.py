#!/usr/bin/env python3
"""
YouTube Bias Analyzer
Analyzes YouTube videos for political bias.
"""

import os
import sys
import re
import json
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import logging

# Import our modules
from model.youtube_bias_classifier import YouTubeBiasClassifier, BiasDirection

# YouTube processing libraries
try:
    import yt_dlp
    from youtube_transcript_api import YouTubeTranscriptApi
    YOUTUBE_AVAILABLE = True
except ImportError:
    YOUTUBE_AVAILABLE = False
    print("Warning: YouTube libraries not available. Install with: pip install yt-dlp youtube-transcript-api")

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class YouTubeBiasAnalyzer:
    """
    Analyzes YouTube videos for political bias by extracting information and classifying it.
    """
    
    def __init__(self, classifier_model_path: str = None, 
                 confidence_threshold: float = 0.6):
        """
        Initialize the YouTube bias analyzer.
        
        Args:
            classifier_model_path: Path to the trained bias classifier model
            confidence_threshold: Minimum confidence to accept bias classifier results
        """
        # Use the model in the model/pkl directory
        if classifier_model_path is None:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            classifier_model_path = os.path.join(script_dir, "model", "pkl", "bias_classifier_model.pkl")
        
        # Ensure we use the absolute path for the model
        if not os.path.isabs(classifier_model_path):
            script_dir = os.path.dirname(os.path.abspath(__file__))
            classifier_model_path = os.path.join(script_dir, classifier_model_path)
        
        self.classifier = YouTubeBiasClassifier(classifier_model_path)
        self.confidence_threshold = confidence_threshold
        
        # Initialize political transformer as fallback
        self.transformer_analyzer = None
        try:
            # Political transformer is now in the same directory
            from political_transformer.political_transformer_analyzer import PoliticalTransformerAnalyzer
            self.transformer_analyzer = PoliticalTransformerAnalyzer()
            logger.info("✅ Political Transformer Analyzer initialized for fallback analysis")
        except Exception as e:
            logger.warning(f"⚠️  Could not initialize Political Transformer: {e}")
        
        # Try to load the trained model
        if not self.classifier.load_model():
            logger.warning("⚠️  No trained model found. Please train the classifier first.")
            logger.info("   Run: python youtube_bias_classifier.py")
        
        logger.info("✅ YouTube Bias Analyzer initialized")
        logger.info(f"📊 Source database size: {len(self.classifier.source_database)} sources")
        logger.info(f"🎯 Confidence threshold: {self.confidence_threshold}")
    
    def extract_video_id(self, url: str) -> str:
        """Extract video ID from various YouTube URL formats"""
        patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/|youtube\.com\/shorts\/)([^&\n?#]+)',
            r'youtube\.com\/watch\?.*v=([^&\n?#]+)',
            r'youtu\.be\/([^&\n?#]+)',
            r'youtube\.com\/embed\/([^&\n?#]+)',
            r'youtube\.com\/shorts\/([^&\n?#]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        return url  # Assume it's already a video ID
    
    def extract_video_info(self, url: str) -> Dict:
        """
        Extract comprehensive information from a YouTube video.
        
        Args:
            url: YouTube video URL
            
        Returns:
            Dictionary with extracted video information
        """
        if not YOUTUBE_AVAILABLE:
            logger.error("❌ YouTube libraries not available")
            return {}
        
        video_id = self.extract_video_id(url)
        logger.info(f"🔍 Extracting information for video ID: {video_id}")
        
        # Configure yt-dlp
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
            'writeinfojson': False,
            'skip_download': True
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                logger.info("📥 Fetching video metadata...")
                info = ydl.extract_info(url, download=False)
                
                # Extract basic information
                video_info = {
                    'video_id': video_id,
                    'title': info.get('title', ''),
                    'description': info.get('description', ''),
                    'uploader': info.get('uploader', ''),
                    'uploader_id': info.get('uploader_id', ''),
                    'channel_url': info.get('channel_url', ''),
                    'tags': info.get('tags', []),
                    'categories': info.get('categories', []),
                    'duration': info.get('duration', 0),
                    'view_count': info.get('view_count', 0),
                    'like_count': info.get('like_count', 0),
                    'upload_date': info.get('upload_date', ''),
                    'webpage_url': info.get('webpage_url', ''),
                    'thumbnail': info.get('thumbnail', ''),
                    'language': info.get('language', ''),
                    'age_limit': info.get('age_limit', 0),
                    'is_live': info.get('is_live', False),
                    'live_status': info.get('live_status', 'not_live')
                }
                
                logger.info(f"✅ Extracted metadata for: {video_info['title']}")
                
                # Try to get transcript
                try:
                    logger.info("📝 Attempting to extract transcript...")
                    transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
                    transcript_text = ' '.join([entry['text'] for entry in transcript_list])
                    video_info['transcript'] = transcript_text
                    logger.info(f"✅ Extracted transcript ({len(transcript_text)} characters)")
                except Exception as e:
                    logger.warning(f"⚠️  Could not extract transcript: {e}")
                    video_info['transcript'] = ''
                
                return video_info
                
        except Exception as e:
            logger.error(f"❌ Error extracting video information: {e}")
            return {}
    
    def prepare_classification_data(self, video_info: Dict) -> Dict:
        """
        Prepare video information for bias classification.
        
        Args:
            video_info: Raw video information from YouTube
            
        Returns:
            Dictionary formatted for bias classifier
        """
        # Extract and clean title
        title = video_info.get('title', '').strip()
        
        # Process tags
        tags = video_info.get('tags', [])
        if isinstance(tags, list):
            tags_text = ', '.join(tags)
        else:
            tags_text = str(tags)
        
        # Use uploader as source
        source = video_info.get('uploader', '')
        
        # Combine description and transcript for main text
        description = video_info.get('description', '')
        transcript = video_info.get('transcript', '')
        
        # Combine text sources, prioritizing transcript
        if transcript:
            main_text = transcript
            if description and len(description) > 100:
                main_text = f"{transcript}\n\n{description}"
        else:
            main_text = description
        
        # Create heading from title (first 100 characters)
        heading = title[:100] if title else ''
        
        classification_data = {
            'title': title,
            'tags': tags_text,
            'heading': heading,
            'source': source,
            'text': main_text,
            'video_id': video_info.get('video_id', ''),
            'uploader': source,
            'duration': video_info.get('duration', 0),
            'view_count': video_info.get('view_count', 0),
            'upload_date': video_info.get('upload_date', '')
        }
        
        return classification_data
    
    def run_transformer_fallback(self, video_info: Dict) -> Dict:
        """
        Run political transformer analysis as fallback when bias classifier confidence is low.
        
        Args:
            video_info: Video information dictionary
            
        Returns:
            Dictionary with transformer analysis results
        """
        if not self.transformer_analyzer:
            return {'error': 'Political Transformer not available'}
        
        logger.info(f"🤖 Running Political Transformer fallback analysis...")
        
        try:
            # Use transcript if available, otherwise use description
            text_to_analyze = video_info.get('transcript', '')
            if not text_to_analyze:
                text_to_analyze = video_info.get('description', '')
            
            if not text_to_analyze:
                return {'error': 'No text content available for transformer analysis'}
            
            # Analyze with transformer
            result = self.transformer_analyzer.analyze_transcript(
                text_to_analyze, 
                video_info.get('title', 'Unknown Video')
            )
            
            if result.get('success', False):
                aggregated = result.get('aggregated_results', {})
                
                # Map transformer results to our bias format
                leaning_category = aggregated.get('leaning_category', 'Center')
                political_score = aggregated.get('political_score', 0)
                overall_confidence = aggregated.get('overall_confidence', 0.5)
                
                # Convert to our bias format
                if 'left' in leaning_category.lower():
                    bias = 'left'
                elif 'right' in leaning_category.lower():
                    bias = 'right'
                else:
                    bias = 'center'
                
                # Create probabilities dict
                probabilities = {
                    'left': 0.0,
                    'center': 0.0,
                    'right': 0.0
                }
                probabilities[bias] = overall_confidence
                
                # Distribute remaining probability
                remaining = 1.0 - overall_confidence
                if remaining > 0:
                    if bias == 'center':
                        probabilities['left'] = remaining / 2
                        probabilities['right'] = remaining / 2
                    elif bias == 'left':
                        probabilities['center'] = remaining
                    else:  # right
                        probabilities['center'] = remaining
                
                return {
                    'success': True,
                    'predicted_bias': bias,
                    'confidence': overall_confidence,
                    'probabilities': probabilities,
                    'model_version': 'transformer-fallback',
                    'features_used': ['transcript_analysis'],
                    'transformer_results': aggregated,
                    'method': 'transformer_fallback'
                }
            else:
                return {'error': result.get('error', 'Transformer analysis failed')}
                
        except Exception as e:
            return {'error': f'Transformer analysis error: {str(e)}'}
    
    def analyze_bias(self, url: str, save_to_kb: bool = True) -> Dict:
        """
        Complete analysis of a YouTube video for political bias.
        This is the main function that orchestrates the entire analysis flow.
        
        Args:
            url: YouTube video URL
            save_to_kb: Whether to save results to knowledge base
            
        Returns:
            Dictionary with analysis results
        """
        logger.info(f"🎬 Analyzing YouTube video: {url}")
        logger.info("=" * 60)
        
        # Extract video information
        video_info = self.extract_video_info(url)
        if not video_info:
            return {'error': 'Could not extract video information'}
        
        # Prepare for classification
        classification_data = self.prepare_classification_data(video_info)
        
        logger.info(f"📊 Video Information:")
        logger.info(f"   Title: {classification_data['title']}")
        logger.info(f"   Channel: {classification_data['source']}")
        logger.info(f"   Duration: {classification_data['duration']} seconds")
        logger.info(f"   Views: {classification_data['view_count']:,}")
        logger.info(f"   Tags: {classification_data['tags'][:100]}...")
        logger.info(f"   Text length: {len(classification_data['text'])} characters")
        
        # Check if source is known
        source = classification_data['source']
        known_bias = self.classifier._get_known_source_bias(source)
        if known_bias:
            match_type = known_bias.get('match_type', 'unknown')
            if match_type == 'semantic':
                matched_source = known_bias.get('matched_source', source)
                logger.info(f"📚 Semantic match found: '{source}' -> '{matched_source}': {known_bias['bias']} (confidence: {known_bias['confidence']:.2f})")
            else:
                logger.info(f"📚 Known source '{source}': {known_bias['bias']} (confidence: {known_bias['confidence']:.2f})")
        else:
            logger.info(f"🆕 Unknown source '{source}' - will classify based on content")
        
        # Perform bias classification
        logger.info(f"🔍 Performing bias classification...")
        prediction = self.classifier.predict(
            title=classification_data['title'],
            tags=classification_data['tags'],
            heading=classification_data['heading'],
            source=classification_data['source'],
            text=classification_data['text'],
            use_hybrid_approach=True,
            auto_add_to_kb=save_to_kb
        )
        
        # Check if confidence is too low and run transformer fallback
        fallback_used = False
        if prediction.confidence < self.confidence_threshold:
            logger.warning(f"⚠️  Low confidence ({prediction.confidence:.2f} < {self.confidence_threshold}) - running transformer fallback...")
            
            fallback_result = self.run_transformer_fallback(video_info)
            
            if fallback_result.get('success', False):
                logger.info(f"✅ Transformer fallback successful (confidence: {fallback_result['confidence']:.2f})")
                
                # Update the source database with transformer result if save_to_kb is True
                if save_to_kb and source:
                    source_normalized = source.lower().strip()
                    self.classifier.source_database[source_normalized] = {
                        'bias': fallback_result['predicted_bias'],
                        'score': fallback_result['probabilities'].get('right', 0) - fallback_result['probabilities'].get('left', 0),
                        'count': 1,
                        'confidence': fallback_result['confidence'],
                        'total_confidence': fallback_result['confidence'],
                        'last_updated': datetime.now().isoformat()
                    }
                    self.classifier._save_source_database()
                    logger.info(f"💾 Added '{source}' to knowledge base with transformer classification")
                
                prediction = type('Prediction', (), {
                    'predicted_bias': type('BiasDirection', (), {'value': fallback_result['predicted_bias']})(),
                    'confidence': fallback_result['confidence'],
                    'probabilities': fallback_result['probabilities'],
                    'model_version': fallback_result['model_version'],
                    'features_used': fallback_result['features_used'],
                    'source_bias_info': None  # Transformer fallback doesn't use source info
                })()
                fallback_used = True
            else:
                logger.error(f"❌ Transformer fallback failed: {fallback_result.get('error', 'Unknown error')}")
        
        # Prepare results
        results = {
            'video_info': video_info,
            'classification_data': classification_data,
            'bias_prediction': {
                'predicted_bias': prediction.predicted_bias.value,
                'confidence': prediction.confidence,
                'probabilities': prediction.probabilities,
                'model_version': prediction.model_version,
                'features_used': prediction.features_used,
                'source_known': prediction.source_bias_info is not None,
                'source_bias_info': prediction.source_bias_info,
                'fallback_used': fallback_used,
                'confidence_threshold': self.confidence_threshold
            },
            'analysis_timestamp': datetime.now().isoformat()
        }
        
        # Print results
        self._print_results(results)
        
        return results
    
    def _print_results(self, results: Dict) -> None:
        """Print analysis results in a formatted way"""
        prediction = results['bias_prediction']
        video_info = results['video_info']
        
        logger.info(f"🎯 Bias Analysis Results:")
        logger.info("=" * 60)
        logger.info(f"   Predicted Bias: {prediction['predicted_bias'].upper()}")
        logger.info(f"   Confidence: {prediction['confidence']:.2f} ({prediction['confidence']*100:.1f}%)")
        logger.info(f"   Model Version: {prediction['model_version']}")
        logger.info(f"   Features Used: {', '.join(prediction['features_used'])}")
        logger.info(f"   Source Known: {'Yes' if prediction['source_known'] else 'No'}")
        logger.info(f"   Fallback Used: {'Yes' if prediction['fallback_used'] else 'No'}")
        
        if prediction['source_bias_info']:
            source_info = prediction['source_bias_info']
            match_type = source_info.get('match_type', 'unknown')
            if match_type == 'semantic':
                matched_source = source_info.get('matched_source', 'unknown')
                original_source = source_info.get('original_source', 'unknown')
                logger.info(f"   Source History: {source_info['bias']} (score: {source_info['score']:.2f}, count: {source_info['count']})")
                logger.info(f"   Match Type: Semantic ('{original_source}' -> '{matched_source}')")
            else:
                logger.info(f"   Source History: {source_info['bias']} (score: {source_info['score']:.2f}, count: {source_info['count']})")
                logger.info(f"   Match Type: Exact match")
        
        logger.info(f"📊 Probability Distribution:")
        for bias, prob in prediction['probabilities'].items():
            bar_length = int(prob * 20)
            bar = "█" * bar_length + "░" * (20 - bar_length)
            logger.info(f"   {bias.upper():6}: {bar} {prob:.3f} ({prob*100:.1f}%)")
        
        logger.info(f"📈 Video Statistics:")
        logger.info(f"   Duration: {video_info.get('duration', 0)} seconds")
        logger.info(f"   Views: {video_info.get('view_count', 0):,}")
        logger.info(f"   Upload Date: {video_info.get('upload_date', 'Unknown')}")
        logger.info(f"   Language: {video_info.get('language', 'Unknown')}")
        
        # Bias interpretation
        bias = prediction['predicted_bias']
        confidence = prediction['confidence']
        
        logger.info(f"💡 Interpretation:")
        if confidence > 0.8:
            confidence_level = "Very High"
        elif confidence > 0.6:
            confidence_level = "High"
        elif confidence > 0.4:
            confidence_level = "Medium"
        else:
            confidence_level = "Low"
        
        logger.info(f"   This video appears to have {bias} political bias")
        logger.info(f"   Confidence level: {confidence_level}")
        
        if prediction['fallback_used']:
            logger.info(f"   🤖 Analysis method: Transformer fallback (original confidence was too low)")
        else:
            logger.info(f"   🎯 Analysis method: Primary bias classifier")
        
        if bias == 'left':
            logger.info("   💙 Likely progressive/liberal leaning content")
        elif bias == 'right':
            logger.info("   🔴 Likely conservative leaning content")
        else:
            logger.info("   ⚪ Likely centrist/neutral content")