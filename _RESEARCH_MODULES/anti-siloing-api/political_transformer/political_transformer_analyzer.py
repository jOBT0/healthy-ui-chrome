#!/usr/bin/env python3
"""
Political Transformer Analyzer for YouTube Transcripts
Uses Hugging Face model to classify political leaning of sentences and aggregate results
"""

import re
import json
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from collections import Counter, defaultdict
import warnings
warnings.filterwarnings('ignore')

# Transformers and ML libraries
try:
    import torch
    from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
    from sentence_transformers import SentenceTransformer
    TRANSFORMER_AVAILABLE = True
except ImportError:
    TRANSFORMER_AVAILABLE = False
    print("Warning: Transformer libraries not available. Install with: pip install transformers torch sentence-transformers")

# Visualization
try:
    import matplotlib.pyplot as plt
    import seaborn as sns
    import plotly.graph_objects as go
    import plotly.express as px
    from plotly.subplots import make_subplots
    VISUALIZATION_AVAILABLE = True
except ImportError:
    VISUALIZATION_AVAILABLE = False
    print("Warning: Visualization libraries not available. Install with: pip install matplotlib seaborn plotly")

# Custom imports
import sys
import os
from scripts.youtube_transcript import get_transcript


class PoliticalTransformerAnalyzer:
    """
    Political leaning analyzer using Hugging Face transformer model
    """
    
    def __init__(self, model_name: str = None):
        """Initialize the political transformer analyzer"""
        from transformers import AutoTokenizer, AutoModelForSequenceClassification

        self.model_name = model_name or "matous-volf/political-leaning-politics"
        self.model = None
        self.tokenizer = None
        self.classifier = None
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Analysis results storage
        self.sentence_classifications = {}
        self.aggregated_results = {}
        
        # Initialize model
        self._initialize_model()
        
    def _initialize_model(self):
        """Initialize the political leaning classification model"""
        if not TRANSFORMER_AVAILABLE:
            print("Transformer libraries not available. Cannot initialize model.")
            return
        
        try:
            print("Loading political leaning model...")
            
            # Load tokenizer from base model
            from transformers import AutoTokenizer, AutoModelForSequenceClassification
            
            self.tokenizer = AutoTokenizer.from_pretrained("microsoft/deberta-v3-large")
            
            # Load fine-tuned model from custom repo
            self.model = AutoModelForSequenceClassification.from_pretrained("matous-volf/political-leaning-deberta-large")
            
            # Move model to device
            self.model.to(self.device)
            
            self.model_name = "matous-volf/political-leaning-deberta-large"
            print("✓ Political leaning model loaded successfully")
            
        except Exception as e:
            print(f"Error loading political leaning model: {e}")
            self.model = None
            self.tokenizer = None
    
    def split_into_sentences(self, text: str, min_sentences: int = 3, chunk_size: int = 25) -> List[str]:
        """Split text into sentences for analysis. If not enough sentences, split into word chunks."""
        # Simple sentence splitting - can be improved with NLTK
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 10]
        
        # If not enough sentences, partition by word count
        if len(sentences) < min_sentences:
            words = text.split()
            chunks = [" ".join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size)]
            # Filter out very short chunks
            sentences = [chunk.strip() for chunk in chunks if len(chunk.strip().split()) > 5]
        return sentences
    
    def classify_sentences(self, sentences: List[str]) -> Dict:
        """
        Classify political leaning of individual sentences
        
        Args:
            sentences: List of sentences to classify
            
        Returns:
            Dictionary with classification results
        """
        if not self.model or not self.tokenizer:
            raise ValueError("Political leaning model not available")
        
        try:
            print(f"Classifying {len(sentences)} sentences using {self.model_name}...")
            
            # Classify each sentence
            classifications = []
            for i, sentence in enumerate(sentences):
                try:
                    # Tokenize the sentence
                    inputs = self.tokenizer(sentence, return_tensors="pt", truncation=True, max_length=512)
                    inputs = {k: v.to(self.device) for k, v in inputs.items()}
                    
                    # Get model predictions
                    with torch.no_grad():
                        outputs = self.model(**inputs)
                        predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
                        predicted_class = torch.argmax(predictions, dim=1).item()
                        confidence = predictions[0][predicted_class].item()
                    
                    # Map class index to political leaning based on model type
                    label = self._map_class_to_political_leaning(predicted_class, confidence)
                    
                    classifications.append({
                        'sentence': sentence,
                        'classification': label,
                        'confidence': confidence,
                        'sentence_index': i,
                        'raw_class': predicted_class
                    })
                except Exception as e:
                    print(f"Error classifying sentence {i}: {e}")
                    classifications.append({
                        'sentence': sentence,
                        'classification': 'unknown',
                        'confidence': 0.0,
                        'sentence_index': i,
                        'raw_class': -1
                    })
            
            print(f"Successfully classified {len(classifications)} sentences")
            
            return {
                'classifications': classifications,
                'total_sentences': len(sentences),
                'classified_sentences': len(classifications),
                'model_used': self.model_name
            }
            
        except Exception as e:
            print(f"Error in sentence classification: {e}")
            raise
    
    def _map_class_to_political_leaning(self, class_index: int, confidence: float) -> str:
        """Map model class index to political leaning"""
        
        if "political-leaning" in self.model_name.lower():
            # Political leaning DeBERTa model: 0=left, 1=center, 2=right
            if class_index == 0:
                return 'left'
            elif class_index == 1:
                return 'center'
            elif class_index == 2:
                return 'right'
            else:
                return 'center'
        
        elif "offensive" in self.model_name.lower():
            # Offensive language model: 0=not_offensive, 1=offensive
            if class_index == 0:  # not_offensive
                return 'center'  # Neutral content
            else:  # offensive
                return 'center-left'  # Offensive language often associated with liberal criticism
        
        elif "distilbert" in self.model_name.lower():
            # Sentiment model: 0=negative, 1=positive
            if class_index == 0:  # negative
                return 'center-left'  # Negative sentiment often associated with liberal views
            else:  # positive
                return 'center-right'  # Positive sentiment often associated with conservative views
        
        elif "finbert" in self.model_name.lower():
            # FinBERT model: 0=negative, 1=neutral, 2=positive
            if class_index == 0:  # negative
                return 'center-left'  # Negative sentiment often associated with liberal views
            elif class_index == 1:  # neutral
                return 'center'
            else:  # positive
                return 'center-right'  # Positive sentiment often associated with conservative views
        
        else:
            # Default mapping
            if class_index == 0:
                return 'left'
            elif class_index == 1:
                return 'center'
            elif class_index == 2:
                return 'right'
            else:
                return 'center'
    
    def aggregate_results(self, classification_results: Dict) -> Dict:
        """
        Aggregate sentence classifications into overall political analysis
        
        Args:
            classification_results: Results from classify_sentences
            
        Returns:
            Dictionary with aggregated analysis
        """
        try:
            classifications = classification_results['classifications']
            
            # Count classifications
            class_counts = Counter()
            confidence_scores = defaultdict(list)
            sentence_groups = defaultdict(list)
            
            for item in classifications:
                label = item['classification']
                confidence = item['confidence']
                sentence = item['sentence']
                
                class_counts[label] += 1
                confidence_scores[label].append(confidence)
                sentence_groups[label].append({
                    'sentence': sentence,
                    'confidence': confidence
                })
            
            # Calculate statistics
            total_sentences = len(classifications)
            if total_sentences == 0:
                return {"error": "No sentences to analyze"}
            
            # Determine dominant political leaning
            dominant_leaning = max(class_counts.items(), key=lambda x: x[1])[0]
            
            # Calculate average confidence for each class
            avg_confidence = {}
            for label, confidences in confidence_scores.items():
                avg_confidence[label] = np.mean(confidences)
            
            # Calculate overall confidence
            overall_confidence = np.mean([item['confidence'] for item in classifications])
            
            # Create political leaning score (simplified mapping)
            leaning_scores = {
                'left': -1,
                'center-left': -0.5,
                'center': 0,
                'center-right': 0.5,
                'right': 1
            }
            
            # Calculate weighted political score
            weighted_score = 0
            total_weight = 0
            
            for label, count in class_counts.items():
                if label in leaning_scores:
                    weight = count * avg_confidence.get(label, 0.5)
                    weighted_score += leaning_scores[label] * weight
                    total_weight += weight
            
            if total_weight > 0:
                political_score = weighted_score / total_weight
            else:
                political_score = 0
            
            # Determine political leaning category
            if political_score < -0.3:
                leaning_category = "Left"
            elif political_score > 0.3:
                leaning_category = "Right"
            elif abs(political_score) < 0.1:
                leaning_category = "Center"
            elif political_score < 0:
                leaning_category = "Center-Left"
            else:
                leaning_category = "Center-Right"
            
            return {
                'total_sentences': total_sentences,
                'class_distribution': dict(class_counts),
                'dominant_leaning': dominant_leaning,
                'political_score': political_score,
                'leaning_category': leaning_category,
                'overall_confidence': overall_confidence,
                'avg_confidence_by_class': avg_confidence,
                'sentence_groups': dict(sentence_groups),
                'classifications': classifications
            }
            
        except Exception as e:
            print(f"Error in result aggregation: {e}")
            raise
    
    def create_visualizations(self, aggregated_results: Dict) -> Dict:
        """
        Create visualizations of political leaning analysis
        
        Args:
            aggregated_results: Results from aggregate_results
            
        Returns:
            Dictionary with visualization HTML strings
        """
        if not VISUALIZATION_AVAILABLE:
            return {"error": "Visualization libraries not available"}
        
        try:
            visualizations = {}
            
            # 1. Class distribution pie chart
            visualizations['class_distribution'] = self._create_class_distribution_chart(aggregated_results)
            
            # 2. Confidence analysis
            visualizations['confidence_analysis'] = self._create_confidence_analysis(aggregated_results)
            
            # 3. Political score visualization
            visualizations['political_score'] = self._create_political_score_chart(aggregated_results)
            
            # 4. Sentence confidence scatter plot
            visualizations['sentence_confidence'] = self._create_sentence_confidence_plot(aggregated_results)
            
            return visualizations
            
        except Exception as e:
            print(f"Error creating visualizations: {e}")
            return {"error": f"Visualization creation failed: {str(e)}"}
    
    def _create_class_distribution_chart(self, results: Dict) -> str:
        """Create pie chart of political leaning distribution"""
        class_dist = results['class_distribution']
        
        fig = go.Figure(data=go.Pie(
            labels=list(class_dist.keys()),
            values=list(class_dist.values()),
            hole=0.3
        ))
        
        fig.update_layout(
            title="Political Leaning Distribution",
            height=500,
            template="plotly_white"
        )
        
        return fig.to_html(full_html=False)
    
    def _create_confidence_analysis(self, results: Dict) -> str:
        """Create confidence analysis chart"""
        avg_conf = results['avg_confidence_by_class']
        
        fig = go.Figure(data=go.Bar(
            x=list(avg_conf.keys()),
            y=list(avg_conf.values()),
            marker_color='lightblue'
        ))
        
        fig.update_layout(
            title="Average Confidence by Political Leaning",
            xaxis_title="Political Leaning",
            yaxis_title="Average Confidence",
            height=400,
            template="plotly_white"
        )
        
        return fig.to_html(full_html=False)
    
    def _create_political_score_chart(self, results: Dict) -> str:
        """Create political score visualization"""
        score = results['political_score']
        category = results['leaning_category']
        
        # Create a gauge-like visualization
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=score,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': f"Political Score: {category}"},
            delta={'reference': 0},
            gauge={
                'axis': {'range': [-1, 1]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [-1, -0.3], 'color': "lightcoral"},
                    {'range': [-0.3, 0.1], 'color': "lightyellow"},
                    {'range': [0.1, 0.3], 'color': "lightyellow"},
                    {'range': [0.3, 1], 'color': "lightblue"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': score
                }
            }
        ))
        
        fig.update_layout(height=400)
        return fig.to_html(full_html=False)
    
    def _create_sentence_confidence_plot(self, results: Dict) -> str:
        """Create scatter plot of sentence confidence by class"""
        classifications = results['classifications']
        
        # Prepare data
        x_data = []
        y_data = []
        colors = []
        labels = []
        
        for item in classifications:
            x_data.append(item['sentence_index'])
            y_data.append(item['confidence'])
            colors.append(item['classification'])
            labels.append(item['sentence'][:50] + "...")
        
        fig = go.Figure()
        
        # Color mapping
        color_map = {
            'left': 'red',
            'center-left': 'orange',
            'center': 'yellow',
            'center-right': 'lightblue',
            'right': 'blue'
        }
        
        for class_name in set(colors):
            mask = [c == class_name for c in colors]
            fig.add_trace(go.Scatter(
                x=[x_data[i] for i in range(len(x_data)) if mask[i]],
                y=[y_data[i] for i in range(len(y_data)) if mask[i]],
                mode='markers',
                name=class_name,
                marker=dict(color=color_map.get(class_name, 'gray')),
                text=[labels[i] for i in range(len(labels)) if mask[i]],
                hovertemplate='<b>%{text}</b><br>Confidence: %{y:.3f}<extra></extra>'
            ))
        
        fig.update_layout(
            title="Sentence Confidence by Political Leaning",
            xaxis_title="Sentence Index",
            yaxis_title="Confidence Score",
            height=500,
            template="plotly_white"
        )
        
        return fig.to_html(full_html=False)
    
    def analyze_transcript(self, transcript: str, video_title: str = "Unknown Video") -> Dict:
        """
        Complete analysis pipeline for a transcript
        
        Args:
            transcript: The transcript text
            video_title: Title of the video for context
            
        Returns:
            Complete analysis results
        """
        try:
            print(f"Analyzing transcript with {len(transcript)} characters...")
            
            # Split into sentences
            sentences = self.split_into_sentences(transcript)
            
            if len(sentences) < 3:
                return {"error": "Not enough sentences for meaningful analysis"}
            
            print(f"Split transcript into {len(sentences)} sentences")
            
            # Classify sentences
            classification_results = self.classify_sentences(sentences)
            
            # Aggregate results
            aggregated_results = self.aggregate_results(classification_results)
            
            if 'error' in aggregated_results:
                return aggregated_results
            
            # Create visualizations
            visualizations = self.create_visualizations(aggregated_results)
            
            return {
                'success': True,
                'video_title': video_title,
                'transcript_length': len(transcript),
                'sentence_count': len(sentences),
                'classification_results': classification_results,
                'aggregated_results': aggregated_results,
                'visualizations': visualizations
            }
            
        except Exception as e:
            return {"error": f"Analysis failed: {str(e)}"}
    
    def analyze_youtube_video(self, video_url: str) -> Dict:
        """
        Analyze political leaning in a YouTube video
        
        Args:
            video_url: YouTube video URL
            
        Returns:
            Dictionary with political analysis results
        """
        try:
            # Extract transcript
            transcript_result = get_transcript(video_url)
            
            if not transcript_result.get('success', False):
                return {
                    'success': False,
                    'error': transcript_result.get('error', 'Could not extract transcript'),
                    'video_url': video_url
                }
            
            transcript = transcript_result['transcript_text']
            video_title = transcript_result.get('title', 'Unknown Video')
            
            # Analyze the transcript
            return self.analyze_transcript(transcript, video_title)
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Analysis failed: {str(e)}',
                'video_url': video_url
            }


def main():
    """Test the political transformer analyzer"""
    print("Political Transformer Analyzer")
    print("=" * 40)
    
    try:
        analyzer = PoliticalTransformerAnalyzer()
        print("✅ Political Transformer Analyzer initialized successfully")
        
        # Test with sample text
        sample_transcript = """
        The government should reduce regulations and allow free market principles to drive economic growth. 
        Lower taxes will stimulate business investment and create jobs for hardworking Americans. 
        We need to strengthen our borders and enforce immigration laws. 
        The rule of law is fundamental to our democracy and national security.
        Traditional family values are the foundation of a strong society.
        """
        
        print("\n🔍 Analyzing sample transcript...")
        results = analyzer.analyze_transcript(sample_transcript, "Sample Political Video")
        
        if results.get('success'):
            print("✅ Analysis completed successfully!")
            print(f"Transcript length: {results['transcript_length']} characters")
            print(f"Sentences analyzed: {results['sentence_count']}")
            
            agg_results = results['aggregated_results']
            print(f"Political leaning: {agg_results['leaning_category']}")
            print(f"Political score: {agg_results['political_score']:.3f}")
            print(f"Overall confidence: {agg_results['overall_confidence']:.3f}")
            print(f"Class distribution: {agg_results['class_distribution']}")
        else:
            print(f"❌ Analysis failed: {results['error']}")
            
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    main() 