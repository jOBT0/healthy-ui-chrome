#!/usr/bin/env python3
"""
YouTube Bias Classifier
Multinomial classifier for detecting political leaning in YouTube content and news sources.
"""

import os
import re
import json
import pickle
import logging
import csv
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Union
from dataclasses import dataclass
from enum import Enum
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder
import warnings
warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BiasDirection(Enum):
    """Enum for bias direction"""
    LEFT = "left"
    CENTER = "center"
    RIGHT = "right"
    UNKNOWN = "unknown"


@dataclass
class BiasPrediction:
    """Data class for bias prediction results"""
    predicted_bias: BiasDirection
    confidence: float
    probabilities: Dict[str, float]
    features_used: List[str]
    model_version: str
    source_bias_info: Optional[Dict] = None


class YouTubeBiasClassifier:
    """
    Multinomial classifier for detecting political bias in YouTube content and news sources.
    Uses TF-IDF features and multiple classifier options.
    """
    
    def __init__(self, model_path: str = "pkl/bias_classifier_model.pkl", model_type: str = "multinomial_nb", 
                 weights: Dict[str, float] = None, vectorizer_params: Dict = None):
        """
        Initialize the bias classifier.
        
        Args:
            model_path: Path to save/load the trained model
            model_type: Type of classifier ("multinomial_nb", "random_forest", "svm")
            weights: Feature weights (title, tags, heading, source, text)
            vectorizer_params: TF-IDF vectorizer parameters
        """
        self.model_path = model_path
        self.model_type = model_type
        self.pipeline = None
        self.feature_names = None
        self.is_trained = False
        
        # Dynamic source database - built during training
        self.source_database = {}  # {source_name: {'bias': 'left/center/right', 'score': float, 'count': int, 'confidence': float}}
        # Use absolute path to db directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(script_dir, "../db", "source_database.json")
        
        # Default feature weights
        self.weights = weights or {
            'title': 3.0,      # Title importance
            'tags': 1.0,       # Tag importance
            'heading': 2.0,    # Heading importance
            'source': 4.5,     # Source importance (low for unknown sources)
            'text': 1.5        # Text importance
        }
        
        # Default vectorizer parameters
        self.vectorizer_params = vectorizer_params or {
            'max_features': 6000,
            'ngram_range': (1, 2),
            'stop_words': 'english',
            'min_df': 3,
            'max_df': 0.90,
            'lowercase': True,
            'strip_accents': 'unicode',
            'sublinear_tf': True,
            'use_idf': True
        }
        
        self._init_components()
        # Don't load database here - it will be loaded when model is loaded
        logger.info(f"Classifier initialized with {model_type} model")
    
    def _init_components(self):
        """Initialize the classifier components"""
        # TF-IDF Vectorizer with configurable parameters
        self.vectorizer = TfidfVectorizer(**self.vectorizer_params)
        
        # Label encoder for bias directions
        self.label_encoder = LabelEncoder()
        
        # Initialize classifier based on type with optimized parameters
        if self.model_type == "multinomial_nb":
            self.model = MultinomialNB(alpha=0.5)  # Reduced from 1.0 for better performance
        elif self.model_type == "random_forest":
            self.model = RandomForestClassifier(
                n_estimators=200,      # Increased from 100
                max_depth=15,          # Increased from 10
                min_samples_split=5,   # Added parameter
                min_samples_leaf=2,    # Added parameter
                random_state=42,
                n_jobs=-1,
                class_weight='balanced'  # Handle class imbalance
            )
        elif self.model_type == "svm":
            from sklearn.svm import LinearSVC
            self.model = LinearSVC(
                C=1.0,
                class_weight='balanced',
                random_state=42,
                max_iter=2000
            )
        else:
            raise ValueError(f"Unsupported model type: {self.model_type}")
        
        # Create pipeline
        self.pipeline = Pipeline([
            ('vectorizer', self.vectorizer),
            ('classifier', self.model)
        ])
    
    def preprocess_text(self, text: str) -> str:
        """
        Preprocess text for classification.
        
        Args:
            text: Raw text to preprocess
            
        Returns:
            Preprocessed text
        """
        if not text or pd.isna(text):
            return ""
        
        # Convert to string
        text = str(text)
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters but keep spaces
        text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def combine_features(self, title: str = "", tags: str = "", heading: str = "", 
                        source: str = "", text: str = "", custom_weights: Dict[str, float] = None) -> str:
        """
        Combine all text features into a single string for classification with weighted repetition.
        
        Args:
            title: Article/video title
            tags: Tags or keywords
            heading: Article heading
            source: News source name
            text: Main text content
            custom_weights: Optional custom feature weights dictionary
            
        Returns:
            Combined text string with weighted features
        """
        # Use custom weights if provided, otherwise use default weights
        weights = custom_weights if custom_weights is not None else self.weights
        
        features = []
        
        # Add each feature with weighted repetition based on importance
        if title:
            title_processed = self.preprocess_text(title)
            # Repeat title based on its weight
            for _ in range(int(weights['title'])):
                features.append(f"TITLE: {title_processed}")
        
        if tags:
            # Handle tags as list or string
            if isinstance(tags, list):
                tags_text = " ".join(tags)
            else:
                tags_text = str(tags)
            tags_processed = self.preprocess_text(tags_text)
            # Repeat tags based on their weight
            for _ in range(int(weights['tags'])):
                features.append(f"TAGS: {tags_processed}")
        
        if heading:
            heading_processed = self.preprocess_text(heading)
            # Repeat heading based on its weight
            for _ in range(int(weights['heading'])):
                features.append(f"HEADING: {heading_processed}")
        
        if source:
            source_processed = self.preprocess_text(source)
            # Repeat source based on its weight
            for _ in range(int(weights['source'])):
                features.append(f"SOURCE: {source_processed}")
        
        if text:
            # Truncate text to avoid memory issues
            text_processed = self.preprocess_text(text)
            if len(text_processed) > 3000:  # Increased from 2000
                text_processed = text_processed[:3000] + "..."
            # Repeat text based on its weight
            for _ in range(int(weights['text'])):
                features.append(f"TEXT: {text_processed}")
        
        return " ".join(features)
    
    def _update_source_database(self, source: str, bias: str, confidence: float, score: float):
        """
        Update the source database with new bias information.
        Uses semantic matching to update existing similar sources.
        
        Args:
            source: Source name
            bias: Predicted bias (left/center/right)
            confidence: Prediction confidence
            score: Numerical bias score (-1 to 1)
        """
        if not source or pd.isna(source) or str(source).strip() == "":
            return
        
        source_normalized = str(source).lower().strip()
        
        # Check for exact match first
        if source_normalized in self.source_database:
            # Update existing source
            current = self.source_database[source_normalized]
            current['count'] += 1
            
            # Update running average of score
            current['score'] = (current['score'] * (current['count'] - 1) + score) / current['count']
            
            # Update confidence (average of all confidences)
            current['total_confidence'] += confidence
            current['confidence'] = current['total_confidence'] / current['count']
            
            # Update bias based on new average score
            if current['score'] < -0.3:
                current['bias'] = 'left'
            elif current['score'] > 0.3:
                current['bias'] = 'right'
            else:
                current['bias'] = 'center'
            
            current['last_updated'] = datetime.now().isoformat()
            logger.info(f"Updated exact match source: '{source_normalized}' (count: {current['count']})")
            
        else:
            # Check for semantic match
            matched_source = self._find_semantic_match(source_normalized, similarity_threshold=0.85)
            
            if matched_source:
                # Update the matched source (use exact name from database)
                current = self.source_database[matched_source]
                current['count'] += 1
                
                # Update running average of score
                current['score'] = (current['score'] * (current['count'] - 1) + score) / current['count']
                
                # Update confidence (average of all confidences)
                current['total_confidence'] += confidence
                current['confidence'] = current['total_confidence'] / current['count']
                
                # Update bias based on new average score
                if current['score'] < -0.3:
                    current['bias'] = 'left'
                elif current['score'] > 0.3:
                    current['bias'] = 'right'
                else:
                    current['bias'] = 'center'
                
                current['last_updated'] = datetime.now().isoformat()
                
                logger.info(f"Updated semantically matched source: '{source_normalized}' -> '{matched_source}' (count: {current['count']})")
                
            else:
                # New source
                self.source_database[source_normalized] = {
                    'bias': bias,
                    'score': score,
                    'count': 1,
                    'confidence': confidence,
                    'total_confidence': confidence,
                    'last_updated': datetime.now().isoformat()
                }
                logger.info(f"Added new source: '{source_normalized}' (count: 1)")
        
        # Save database after each update
        self._save_source_database()
    
    def _load_data(self, csv_path: str) -> tuple[list, list]:
        """Load and preprocess training data from CSV"""
        try:
            print("📊 Loading CSV data...")
            df = pd.read_csv(csv_path)
            print(f"✅ Loaded {len(df)} samples")
            
            texts, labels = [], []
            print("🔄 Preprocessing text data...")
            total = len(df)
            
            for i, (_, row) in enumerate(df.iterrows()):
                if i % 1000 == 0:
                    progress = (i / total) * 100
                    print(f"   Progress: {i}/{total} ({progress:.1f}%)")
                
                combined = self.combine_features(
                    title=row.get('title', ''),
                    tags=row.get('tags', ''),
                    heading=row.get('heading', ''),
                    source=row.get('source', ''),
                    text=row.get('text', '')
                )
                
                if combined.strip():
                    texts.append(combined)
                    labels.append(row.get('bias_rating', 'unknown'))
            
            print(f"✅ Preprocessed {len(texts)} valid samples")
            return texts, labels
            
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            return [], []
    
    def _build_source_database(self, csv_path: str):
        """
        Build source database by analyzing training data.
        This creates initial bias scores for sources based on their content.
        """
        print("🏗️ Building source database from training data...")
        
        try:
            df = pd.read_csv(csv_path)
            print(f"📊 Loaded CSV with {len(df)} rows")
            print(f"📋 CSV columns: {list(df.columns)}")
            
            # Check for NaN values in source column
            source_nan_count = df['source'].isna().sum()
            print(f"⚠️ Found {source_nan_count} NaN values in source column")
            
            source_bias_counts = {}
            
            # Count bias occurrences for each source
            for _, row in df.iterrows():
                source_raw = row.get('source', '')
                # Handle NaN/float values in source field
                if pd.isna(source_raw) or source_raw == '':
                    continue
                source = str(source_raw).lower().strip()
                bias = row.get('bias_rating', 'unknown')
                
                if source and bias in ['left', 'center', 'right']:
                    if source not in source_bias_counts:
                        source_bias_counts[source] = {'left': 0, 'center': 0, 'right': 0, 'total': 0}
                    
                    source_bias_counts[source][bias] += 1
                    source_bias_counts[source]['total'] += 1
            
            # Calculate bias scores for each source
            for source, counts in source_bias_counts.items():
                if counts['total'] >= 3:  # Only include sources with at least 3 samples
                    # Calculate score: (right_count - left_count) / total_count
                    score = (counts['right'] - counts['left']) / counts['total']
                    
                    # Determine bias
                    if score < -0.3:
                        bias = 'left'
                    elif score > 0.3:
                        bias = 'right'
                    else:
                        bias = 'center'
                    
                    # Calculate confidence based on sample size and consistency
                    max_count = max(counts['left'], counts['center'], counts['right'])
                    confidence = min(0.95, 0.5 + (max_count / counts['total']) * 0.4)
                    
                    self.source_database[source] = {
                        'bias': bias,
                        'score': score,
                        'count': counts['total'],
                        'confidence': confidence,
                        'total_confidence': confidence * counts['total'],
                        'last_updated': datetime.now().isoformat()
                    }
            
            print(f"✅ Built source database with {len(self.source_database)} sources")
            
            # Debug: Show some sources
            if self.source_database:
                print("📊 Sample sources in database:")
                for i, (source, data) in enumerate(list(self.source_database.items())[:5]):
                    print(f"   {source}: {data['bias']} (score: {data['score']:.2f}, count: {data['count']})")
            
            # Save the built database
            success = self._save_source_database()
            if success:
                print(f"💾 Source database saved to: {self.db_path}")
            else:
                print("❌ Failed to save source database")
            
        except Exception as e:
            logger.error(f"Error building source database: {e}")
    
    def train(self, csv_path: str, test_size: float = 0.1, random_state: int = 42, 
              use_grid_search: bool = False, skip_cv: bool = False) -> Dict:
        """Train the bias classifier"""
        try:
            # Build source database first
            self._build_source_database(csv_path)
            
            # Load data
            texts, labels = self._load_data(csv_path)
            if len(texts) == 0:
                raise ValueError("No valid training data found")
            
            # Split data
            print("📈 Splitting data into train/test sets...")
            X_train, X_test, y_train, y_test = train_test_split(
                texts, labels, test_size=test_size, random_state=random_state, stratify=labels
            )
            
            print(f"✅ Training set: {len(X_train)} samples")
            print(f"✅ Test set: {len(X_test)} samples")
            
            # Hyperparameter tuning
            if use_grid_search:
                print("🔍 Performing hyperparameter tuning...")
                self._grid_search(X_train, y_train)
            else:
                # Train pipeline
                print("🤖 Training the classifier...")
                self.pipeline.fit(X_train, y_train)
                print("✅ Training completed!")
            
            # Evaluate
            print("�� Making predictions on test set...")
            y_pred = self.pipeline.predict(X_test)
            y_proba = self.pipeline.predict_proba(X_test) if hasattr(self.pipeline, 'predict_proba') else None
            
            print("📈 Calculating performance metrics...")
            accuracy = accuracy_score(y_test, y_pred)
            class_report = classification_report(y_test, y_pred, output_dict=True)
            conf_matrix = confusion_matrix(y_test, y_pred)
            
            # Cross-validation
            if skip_cv:
                print("⏭️ Skipping cross-validation...")
                cv_scores = np.array([accuracy])
            else:
                print("🔄 Performing cross-validation (10 folds)...")
                cv_scores = cross_val_score(self.pipeline, texts, labels, cv=10, scoring='accuracy')
                print("✅ Cross-validation completed!")
            
            # Store feature names
            self.feature_names = self.pipeline.named_steps['vectorizer'].get_feature_names_out()
            self.is_trained = True
            
            # Save model
            print("💾 Saving trained model...")
            self.save_model()
            print("✅ Model saved successfully!")
            
            # Results
            results = {
                'accuracy': accuracy,
                'cv_mean': cv_scores.mean(),
                'cv_std': cv_scores.std(),
                'classification_report': class_report,
                'confusion_matrix': conf_matrix.tolist(),
                'feature_count': len(self.feature_names),
                'training_samples': len(X_train),
                'test_samples': len(X_test),
                'class_distribution': pd.Series(labels).value_counts().to_dict(),
                'weights': self.weights,
                'vectorizer_params': self.vectorizer_params,
                'model_type': self.model_type,
                'source_database_size': len(self.source_database)
            }
            
            print("\n🎉 Training Results:")
            print(f"   Accuracy: {accuracy:.3f} ({accuracy*100:.1f}%)")
            print(f"   Cross-validation: {cv_scores.mean():.3f} (+/- {cv_scores.std() * 2:.3f})")
            print(f"   Features used: {len(self.feature_names)}")
            print(f"   Model type: {self.model_type}")
            print(f"   Sources in database: {len(self.source_database)}")
            
            return results
            
        except Exception as e:
            logger.error(f"Error during training: {e}")
            return {}
    
    def _perform_grid_search(self, X_train: List[str], y_train: List[str]):
        """Perform hyperparameter tuning using GridSearchCV"""
        if self.model_type == "multinomial_nb":
            param_grid = {
                'vectorizer__max_features': [5000, 8000, 10000],
                'vectorizer__ngram_range': [(1, 2), (1, 3)],
                'classifier__alpha': [0.1, 0.5, 1.0, 2.0]
            }
        elif self.model_type == "random_forest":
            param_grid = {
                'vectorizer__max_features': [5000, 8000],
                'classifier__n_estimators': [100, 200],
                'classifier__max_depth': [10, 15, 20],
                'classifier__min_samples_split': [2, 5, 10]
            }
        else:
            # For SVM, use simpler grid
            param_grid = {
                'vectorizer__max_features': [5000, 8000],
                'classifier__C': [0.1, 1.0, 10.0]
            }
        
        grid_search = GridSearchCV(
            self.pipeline, 
            param_grid, 
            cv=5, 
            scoring='accuracy',
            n_jobs=-1,
            verbose=1
        )
        
        grid_search.fit(X_train, y_train)
        
        logger.info(f"Best parameters: {grid_search.best_params_}")
        logger.info(f"Best cross-validation score: {grid_search.best_score_:.3f}")
        
        # Update pipeline with best parameters
        self.pipeline = grid_search.best_estimator_
    
    def predict(self, title: str = "", tags: str = "", heading: str = "", 
               source: str = "", text: str = "", is_unknown_source: bool = False,
               use_hybrid_approach: bool = True, auto_add_to_kb: bool = True) -> BiasPrediction:
        """
        Predict political bias for given content.
        
        Args:
            title: Article/video title
            tags: Tags or keywords
            heading: Article heading
            source: News source name
            text: Main text content
            is_unknown_source: Whether this is an unknown source (adjusts weights)
            use_hybrid_approach: Whether to use hybrid source/content approach
            auto_add_to_kb: Whether to automatically add unknown sources to knowledge base
            
        Returns:
            BiasPrediction object with results
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        try:
            # Always update database after classification
            source_updated = False
            matched_source_name = None
            
            # Hybrid approach: Check if source is known first
            if use_hybrid_approach and source:
                known_bias = self._get_known_source_bias(source)
                if known_bias:
                    print(f"📚 Using known source bias for '{source}': {known_bias['bias']}")
                    
                    # Update the database count and confidence for this source
                    if known_bias.get('match_type') == 'semantic':
                        matched_source_name = known_bias.get('matched_source')
                        if matched_source_name:
                            current = self.source_database[matched_source_name]
                            old_count = current['count']
                            old_total_confidence = current['total_confidence']
                            
                            # Update count and confidence
                            current['count'] += 1
                            current['total_confidence'] += known_bias['confidence']
                            current['confidence'] = current['total_confidence'] / current['count']  # Average confidence
                            current['last_updated'] = datetime.now().isoformat()
                            
                            logger.info(f"Updated semantic match: '{source}' -> '{matched_source_name}': count {old_count}->{current['count']}, avg confidence {current['confidence']:.3f}")
                            self._save_source_database()
                            source_updated = True
                    else:
                        # Exact match
                        source_lower = source.lower().strip()
                        current = self.source_database[source_lower]
                        old_count = current['count']
                        old_total_confidence = current['total_confidence']
                        
                        # Update count and confidence
                        current['count'] += 1
                        current['total_confidence'] += known_bias['confidence']
                        current['confidence'] = current['total_confidence'] / current['count']  # Average confidence
                        current['last_updated'] = datetime.now().isoformat()
                        
                        logger.info(f"Updated exact match: '{source}': count {old_count}->{current['count']}, avg confidence {current['confidence']:.3f}")
                        self._save_source_database()
                        source_updated = True
                    
                    # Get updated source info after count increment
                    # Use the appropriate source name based on match type
                    if known_bias.get('match_type') == 'semantic':
                        source_key = matched_source_name
                        match_type = 'semantic'
                    else:
                        source_key = source.lower().strip()
                        match_type = 'exact'
                    
                    updated_source_info = self.source_database[source_key].copy()
                    updated_source_info['match_type'] = match_type
                    updated_source_info['matched_source'] = source_key
                    
                    return BiasPrediction(
                        predicted_bias=BiasDirection(known_bias['bias']),
                        confidence=known_bias['confidence'],
                        probabilities={
                            'left': 0.9 if known_bias['bias'] == 'left' else 0.05,
                            'center': 0.9 if known_bias['bias'] == 'center' else 0.05,
                            'right': 0.9 if known_bias['bias'] == 'right' else 0.05
                        },
                        features_used=['source_knowledge_base'],
                        model_version=f"{self.model_type}_source_kb",
                        source_bias_info=updated_source_info
                    )
            
            # If source is unknown or hybrid approach is disabled, use content-based classification
            print(f"🔍 Performing content-based classification for '{source}'")
            
            # Determine if this is an unknown source
            is_unknown = is_unknown_source or (source and self._is_unknown_source(source))
            
            # Use appropriate weights based on source knowledge
            if is_unknown:
                # Use content-focused weights for unknown sources
                content_weights = {
                    'title': 4.0,      # Even more important for unknown sources
                    'tags': 3.0,       # Tags become more important
                    'heading': 3.5,    # Headings very important
                    'source': 0.5,     # Minimize source influence
                    'text': 3.0        # Text becomes more important
                }
                combined_text = self.combine_features(
                    title, tags, heading, source, text, content_weights
                )
            else:
                # Use default weights for known sources
                combined_text = self.combine_features(title, tags, heading, source, text)
            
            if not combined_text.strip():
                return BiasPrediction(
                    predicted_bias=BiasDirection.UNKNOWN,
                    confidence=0.0,
                    probabilities={'left': 0.33, 'center': 0.34, 'right': 0.33},
                    features_used=[],
                    model_version=self.model_type,
                    source_bias_info=None
                )
            
            # Make prediction
            prediction = self.pipeline.predict([combined_text])[0]
            probabilities = self.pipeline.predict_proba([combined_text])[0]
            
            # Get class names and probabilities
            class_names = self.pipeline.classes_
            prob_dict = {class_name: prob for class_name, prob in zip(class_names, probabilities)}
            
            # Get confidence (max probability)
            confidence = max(probabilities)
            
            # Convert prediction to BiasDirection enum
            try:
                predicted_bias = BiasDirection(prediction)
            except ValueError:
                predicted_bias = BiasDirection.UNKNOWN
            
            # ALWAYS update database after classification
            if source and not source_updated:
                # Check for semantic match
                matched_source = self._find_semantic_match(source, similarity_threshold=0.8)
                matched_source_name = self._update_source_in_database(
                    source, predicted_bias.value, confidence, prob_dict, matched_source
                )
                # Save database
                self._save_source_database()
            
            # Prepare source bias info if available
            source_bias_info = None
            if source and 'matched_source_name' in locals():
                if matched_source_name in self.source_database:
                    source_bias_info = self.source_database[matched_source_name].copy()
                    source_bias_info['match_type'] = 'semantic' if matched_source_name != source.lower().strip() else 'exact'
                    source_bias_info['matched_source'] = matched_source_name
                    source_bias_info['original_source'] = source
            
            return BiasPrediction(
                predicted_bias=predicted_bias,
                confidence=confidence,
                probabilities=prob_dict,
                features_used=['title', 'tags', 'heading', 'source', 'text'],
                model_version=self.model_type,
                source_bias_info=source_bias_info
            )
            
        except Exception as e:
            logger.error(f"Error during prediction: {e}")
            return BiasPrediction(
                predicted_bias=BiasDirection.UNKNOWN,
                confidence=0.0,
                probabilities={'left': 0.33, 'center': 0.34, 'right': 0.33},
                features_used=[],
                model_version=self.model_type,
                source_bias_info=None
            )
    
    def _update_source_in_database(self, source: str, predicted_bias: str, confidence: float, 
                                  prob_dict: Dict[str, float], matched_source: str = None) -> str:
        """
        Update source in database with new prediction data.
        
        Args:
            source: Source name
            predicted_bias: Predicted bias
            confidence: Prediction confidence
            prob_dict: Probability dictionary
            matched_source: Already matched source name (if semantic match found)
            
        Returns:
            Updated source name (matched or original)
        """
        if matched_source:
            # Update existing source count and confidence
            current = self.source_database[matched_source]
            old_count = current['count']
            old_total_confidence = current['total_confidence']
            
            current['count'] += 1
            current['total_confidence'] += confidence
            current['confidence'] = current['total_confidence'] / current['count']
            current['last_updated'] = datetime.now().isoformat()
            
            logger.info(f"Updated semantic match: '{source}' -> '{matched_source}': count {old_count}->{current['count']}, avg confidence {current['confidence']:.3f}")
            return matched_source
        else:
            # Create new source entry
            source_normalized = source.lower().strip()
            self.source_database[source_normalized] = {
                'bias': predicted_bias,
                'score': prob_dict.get('right', 0) - prob_dict.get('left', 0),
                'count': 1,
                'confidence': confidence,
                'total_confidence': confidence,
                'last_updated': datetime.now().isoformat()
            }
            logger.info(f"Created new source: '{source_normalized}' (count: 1, confidence: {confidence:.3f})")
            return source_normalized
    
    def _is_unknown_source(self, source: str) -> bool:
        """Check if source is unknown (not in dynamic database)"""
        if not source:
            return True
        
        # Try exact match first
        if source.lower().strip() in self.source_database:
            return False
        
        # Try semantic matching
        matched_source = self._find_semantic_match(source)
        return matched_source is None
    
    def _get_known_source_bias(self, source: str) -> Optional[Dict]:
        """Get bias for known source from dynamic database using semantic matching"""
        if not source:
            return None
        
        # Try exact match first
        source_lower = source.lower().strip()
        if source_lower in self.source_database:
            bias_info = self.source_database[source_lower].copy()
            bias_info['match_type'] = 'exact'
            bias_info['matched_source'] = source_lower
            return bias_info
        
        # Try semantic matching
        matched_source = self._find_semantic_match(source)
        if matched_source:
            logger.info(f"Semantic match found: '{source}' -> '{matched_source}'")
            
            bias_info = self.source_database[matched_source].copy()
            bias_info['match_type'] = 'semantic'
            bias_info['matched_source'] = matched_source
            bias_info['original_source'] = source
            return bias_info
        
        return None
    
    def _find_semantic_match(self, source: str, similarity_threshold: float = 0.8) -> Optional[str]:
        """
        Find semantically similar source in database using fuzzy string matching.
        
        Args:
            source: Source name to match
            similarity_threshold: Minimum similarity score (0.0 to 1.0)
            
        Returns:
            Matched source name from database or None if no match found
        """
        if not source or not self.source_database:
            return None
        
        source_clean = self._normalize_source_name(source)
        best_match = None
        best_score = 0.0
        
        # Debug logging
        logger.debug(f"Looking for semantic match for: '{source}' (normalized: '{source_clean}')")
        
        for db_source in self.source_database.keys():
            db_source_clean = self._normalize_source_name(db_source)
            
            # Calculate similarity score
            similarity = self._calculate_source_similarity(source_clean, db_source_clean)
            
            # Debug logging for high similarity matches
            if similarity > 0.5:
                logger.debug(f"  Potential match: '{db_source}' (normalized: '{db_source_clean}') -> similarity: {similarity:.3f}")
            
            if similarity > best_score and similarity >= similarity_threshold:
                best_score = similarity
                best_match = db_source
        
        if best_match:
            logger.info(f"Semantic match: '{source}' -> '{best_match}' (score: {best_score:.3f})")
        else:
            logger.debug(f"No semantic match found for '{source}' (best score: {best_score:.3f}, threshold: {similarity_threshold})")
        
        return best_match
    
    def _normalize_source_name(self, source: str) -> str:
        """
        Normalize source name for better matching.
        
        Args:
            source: Raw source name
            
        Returns:
            Normalized source name
        """
        if not source:
            return ""
        
        # Convert to lowercase and strip whitespace
        normalized = source.lower().strip()
        
        # Remove text in parentheses and brackets (like "(online news)", "[official]", etc.)
        normalized = re.sub(r'\s*\([^)]*\)', '', normalized)
        normalized = re.sub(r'\s*\[[^\]]*\]', '', normalized)
        
        # Remove common suffixes/prefixes that don't affect core identity
        suffixes_to_remove = [
            ' news', ' network', ' channel', ' tv', ' television',
            ' media', ' broadcasting', ' corporation', ' inc', ' llc',
            ' official', ' verified', ' channel', ' - official',
            ' online', ' digital', ' web', ' website', ' site'
        ]
        
        for suffix in suffixes_to_remove:
            if normalized.endswith(suffix):
                normalized = normalized[:-len(suffix)]
        
        # Remove common prefixes
        prefixes_to_remove = [
            'the ', 'official ', 'verified ', 'official ', 'verified '
        ]
        
        for prefix in prefixes_to_remove:
            if normalized.startswith(prefix):
                normalized = normalized[len(prefix):]
        
        # Remove numbers and special characters (but keep spaces)
        normalized = re.sub(r'[^\w\s]', '', normalized)
        normalized = re.sub(r'\s+', ' ', normalized).strip()
        
        return normalized
    
    def _calculate_source_similarity(self, source1: str, source2: str) -> float:
        """
        Calculate similarity between two source names.
        
        Args:
            source1: First source name (normalized)
            source2: Second source name (normalized)
            
        Returns:
            Similarity score between 0.0 and 1.0
        """
        if not source1 or not source2:
            return 0.0
        
        # If exact match after normalization
        if source1 == source2:
            return 1.0
        
        # Split into words
        words1 = set(source1.split())
        words2 = set(source2.split())
        
        if not words1 or not words2:
            return 0.0
        
        # Calculate Jaccard similarity
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        if union == 0:
            return 0.0
        
        jaccard_similarity = intersection / union
        
        # Calculate substring similarity (for cases like "fox news" vs "fox news 57")
        if source1 in source2 or source2 in source1:
            substring_bonus = 0.3  # Increased bonus for substring matches
        else:
            substring_bonus = 0.0
        
        # Calculate character-level similarity for typos
        char_similarity = self._calculate_character_similarity(source1, source2)
        
        # Special handling for cases where one is a subset of the other
        # e.g., "fox news" vs "fox news (online news)" -> "fox news"
        if len(words1) > 0 and len(words2) > 0:
            if words1.issubset(words2) or words2.issubset(words1):
                subset_bonus = 0.4  # High bonus for subset relationships
            else:
                subset_bonus = 0.0
        else:
            subset_bonus = 0.0
        
        # Combine similarities
        final_similarity = max(jaccard_similarity, char_similarity) + substring_bonus + subset_bonus
        
        return min(final_similarity, 1.0)
    
    def _calculate_character_similarity(self, str1: str, str2: str) -> float:
        """
        Calculate character-level similarity using Levenshtein distance.
        
        Args:
            str1: First string
            str2: Second string
            
        Returns:
            Similarity score between 0.0 and 1.0
        """
        if not str1 or not str2:
            return 0.0
        
        # Simple Levenshtein distance calculation
        def levenshtein_distance(s1, s2):
            if len(s1) < len(s2):
                return levenshtein_distance(s2, s1)
            
            if len(s2) == 0:
                return len(s1)
            
            previous_row = list(range(len(s2) + 1))
            for i, c1 in enumerate(s1):
                current_row = [i + 1]
                for j, c2 in enumerate(s2):
                    insertions = previous_row[j + 1] + 1
                    deletions = current_row[j] + 1
                    substitutions = previous_row[j] + (c1 != c2)
                    current_row.append(min(insertions, deletions, substitutions))
                previous_row = current_row
            
            return previous_row[-1]
        
        distance = levenshtein_distance(str1, str2)
        max_len = max(len(str1), len(str2))
        
        if max_len == 0:
            return 1.0
        
        return 1.0 - (distance / max_len)
    
    def _add_to_knowledge_base(self, source: str, bias_info: Dict, threshold: float = 0.7) -> bool:
        """Add source to knowledge base"""
        try:
            if bias_info.get('confidence', 0) < threshold:
                logger.info(f"Confidence too low ({bias_info.get('confidence', 0):.2f}) to add {source}")
                return False
            
            # Update the source database with new information
            self._update_source_database(
                source=source,
                bias=bias_info['bias'],
                confidence=bias_info['confidence'],
                score=bias_info['score']
            )
            
            logger.info(f"Added {source} to knowledge base: {bias_info}")
            print(f"📚 Added '{source}' to knowledge base: {bias_info['bias']} (confidence: {bias_info['confidence']:.2f})")
            return True
            
        except Exception as e:
            logger.error(f"Error adding {source} to knowledge base: {e}")
            return False
    
    def get_source_database_stats(self) -> Dict:
        """Get statistics about the source database"""
        if not self.source_database:
            return {'total_sources': 0}
        
        total_sources = len(self.source_database)
        bias_counts = {'left': 0, 'center': 0, 'right': 0}
        total_samples = 0
        avg_confidence = 0
        
        for source_info in self.source_database.values():
            bias_counts[source_info['bias']] += 1
            total_samples += source_info['count']
            avg_confidence += source_info['confidence']
        
        avg_confidence /= total_sources if total_sources > 0 else 1
        
        return {
            'total_sources': total_sources,
            'total_samples': total_samples,
            'bias_distribution': bias_counts,
            'average_confidence': avg_confidence,
            'sources_with_high_confidence': len([s for s in self.source_database.values() if s['confidence'] > 0.8])
        }
    
    def get_feature_importance(self, top_n: int = 20) -> Dict[str, List[Tuple[str, float]]]:
        """
        Get feature importance for each class.
        
        Args:
            top_n: Number of top features to return per class
            
        Returns:
            Dictionary with top features for each class
        """
        if not self.is_trained or self.model_type != "multinomial_nb":
            return {}
        
        try:
            # Get feature log probabilities for Naive Bayes
            feature_log_probs = self.model.feature_log_prob_
            class_names = self.pipeline.classes_
            
            importance_dict = {}
            
            for i, class_name in enumerate(class_names):
                # Get log probabilities for this class
                class_log_probs = feature_log_probs[i]
                
                # Create feature-probability pairs
                feature_probs = list(zip(self.feature_names, class_log_probs))
                
                # Sort by probability (descending)
                feature_probs.sort(key=lambda x: x[1], reverse=True)
                
                # Get top N features
                top_features = feature_probs[:top_n]
                
                importance_dict[class_name] = top_features
            
            return importance_dict
            
        except Exception as e:
            logger.error(f"Error getting feature importance: {e}")
            return {}
    
    def save_model(self) -> bool:
        """Save the trained model"""
        try:
            model_data = {
                'pipeline': self.pipeline,
                'feature_names': self.feature_names,
                'model_type': self.model_type,
                'is_trained': self.is_trained,
                'weights': self.weights,
                'vectorizer_params': self.vectorizer_params,
                'source_database': self.source_database  # Save the dynamic database
            }
            
            with open(self.model_path, 'wb') as f:
                pickle.dump(model_data, f)
            
            logger.info(f"Model saved to {self.model_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving model: {e}")
            return False
    
    def load_model(self) -> bool:
        """Load a trained model"""
        try:
            if not os.path.exists(self.model_path):
                logger.warning(f"Model file not found: {self.model_path}")
                return False
            
            with open(self.model_path, 'rb') as f:
                model_data = pickle.load(f)
            
            self.pipeline = model_data['pipeline']
            self.feature_names = model_data['feature_names']
            self.model_type = model_data['model_type']
            self.is_trained = model_data['is_trained']
            self.weights = model_data['weights']
            self.vectorizer_params = model_data['vectorizer_params']
            # Load source database from JSON file instead of model file
            self._load_source_database()
            
            logger.info(f"Model loaded from {self.model_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False
    
    def _save_source_database(self) -> bool:
        """Save source database to JSON file"""
        try:
            # Add metadata
            database_data = {
                'metadata': {
                    'created_at': datetime.now().isoformat(),
                    'total_sources': len(self.source_database),
                    'version': '1.0'
                },
                'sources': self.source_database
            }
            
            with open(self.db_path, 'w', encoding='utf-8') as f:
                json.dump(database_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Source database saved to {self.db_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving source database: {e}")
            return False
    
    def _load_source_database(self) -> bool:
        """Load source database from JSON file"""
        try:
            if not os.path.exists(self.db_path):
                logger.info(f"No existing source database found at {self.db_path}")
                return False
            
            with open(self.db_path, 'r', encoding='utf-8') as f:
                database_data = json.load(f)
            
            self.source_database = database_data.get('sources', {})
            metadata = database_data.get('metadata', {})
            
            logger.info(f"Loaded source database with {len(self.source_database)} sources")
            if metadata:
                logger.info(f"Database created: {metadata.get('created_at', 'Unknown')}")
            
            # Debug output
            if self.source_database:
                print(f"📚 Loaded {len(self.source_database)} sources from database")
                print("📊 Sample sources:")
                for i, (source, data) in enumerate(list(self.source_database.items())[:3]):
                    print(f"   {source}: {data['bias']} (score: {data['score']:.2f}, count: {data['count']})")
            
            return True
            
        except Exception as e:
            logger.error(f"Error loading source database: {e}")
            return False
    
    def export_source_database(self, format: str = 'json', filepath: str = None) -> bool:
        """
        Export source database to different formats
        
        Args:
            format: Export format ('json', 'csv')
            filepath: Custom filepath (optional)
            
        Returns:
            bool: True if successful
        """
        try:
            if not filepath:
                base_path = os.path.splitext(self.db_path)[0]
                filepath = f"{base_path}.{format}"
            
            if format.lower() == 'json':
                # Save as JSON
                database_data = {
                    'metadata': {
                        'exported_at': datetime.now().isoformat(),
                        'total_sources': len(self.source_database),
                        'version': '1.0'
                    },
                    'sources': self.source_database
                }
                
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(database_data, f, indent=2, ensure_ascii=False)
                    
            elif format.lower() == 'csv':
                # Save as CSV
                with open(filepath, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['source', 'bias', 'score', 'count', 'confidence', 'last_updated'])
                    
                    for source, data in self.source_database.items():
                        writer.writerow([
                            source,
                            data['bias'],
                            data['score'],
                            data['count'],
                            data['confidence'],
                            data.get('last_updated', '')
                        ])
            else:
                raise ValueError(f"Unsupported format: {format}")
            
            logger.info(f"Source database exported to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error exporting source database: {e}")
            return False
    
    def evaluate_model(self, csv_path: str) -> Dict:
        """
        Evaluate the trained model on new data.
        
        Args:
            csv_path: Path to CSV file with test data
            
        Returns:
            Dictionary with evaluation metrics
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before evaluation")
        
        try:
            # Load test data
            texts, labels = self._load_data(csv_path)
            
            if len(texts) == 0:
                raise ValueError("No valid test data found")
            
            # Make predictions
            predictions = self.pipeline.predict(texts)
            probabilities = self.pipeline.predict_proba(texts)
            
            # Calculate metrics
            accuracy = accuracy_score(labels, predictions)
            classification_rep = classification_report(labels, predictions, output_dict=True)
            conf_matrix = confusion_matrix(labels, predictions)
            
            # Calculate confidence statistics
            max_probs = np.max(probabilities, axis=1)
            avg_confidence = np.mean(max_probs)
            confidence_std = np.std(max_probs)
            
            results = {
                'accuracy': accuracy,
                'classification_report': classification_rep,
                'confusion_matrix': conf_matrix.tolist(),
                'average_confidence': avg_confidence,
                'confidence_std': confidence_std,
                'test_samples': len(texts),
                'class_distribution': pd.Series(labels).value_counts().to_dict()
            }
            
            logger.info(f"Evaluation completed. Accuracy: {accuracy:.3f}, Avg Confidence: {avg_confidence:.3f}")
            
            return results
            
        except Exception as e:
            logger.error(f"Error during evaluation: {e}")
            return {}


# Example usage and testing
if __name__ == "__main__":
    # Initialize classifier
    classifier = YouTubeBiasClassifier("pkl/bias_classifier_model.pkl", "multinomial_nb")
    
    # Train the model - use __file__ to make path relative to this file's location
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(script_dir, "training", "allsides_balanced_news_headlines-texts.csv")
    if os.path.exists(csv_path):
        print("Training bias classifier...")
        results = classifier.train(csv_path)
        
        if results:
            print(f"Training completed successfully!")
            print(f"Accuracy: {results['accuracy']:.3f}")
            print(f"Cross-validation score: {results['cv_mean']:.3f} (+/- {results['cv_std'] * 2:.3f})")
            print(f"Class distribution: {results['class_distribution']}")
            
            # Test prediction
            test_text = "Gun violence continues to rise across major cities as lawmakers debate new gun control measures"
            prediction = classifier.predict(text=test_text)
            print(f"\nTest prediction: {prediction.predicted_bias.value} (confidence: {prediction.confidence:.3f})")
            print(f"Probabilities: {prediction.probabilities}")
            
            # Get feature importance
            importance = classifier.get_feature_importance(top_n=10)
            print(f"\nTop features for each class:")
            for class_name, features in importance.items():
                print(f"{class_name}: {[f[0] for f in features[:5]]}")
        else:
            print("Training failed!")
    else:
        print(f"CSV file not found: {csv_path}")
        print("Please ensure the training data file is available.") 