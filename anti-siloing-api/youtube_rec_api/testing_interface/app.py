#!/usr/bin/env python3
"""
Flask Web Interface for YouTube Recommendation API Testing
"""

from flask import Flask, render_template, request, jsonify
import sys
import os

# Add the parent directory to the path so we can import the API
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from youtube_rec import generate_recommendations, analyze_bias

app = Flask(__name__)

@app.route('/')
def index():
    """Main page with URL submission form"""
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    """Handle URL analysis and return results"""
    try:
        url = request.form.get('url', '').strip()
        
        if not url:
            return jsonify({'error': 'Please provide a YouTube URL'})

        # Generate recommendations using our API
        result = generate_recommendations(url)
        
        if 'error' in result:
            return jsonify({'error': result['error']})

        # Get the detailed bias analysis data
        bias_prediction = result.get('bias_prediction', {})
        video_info = result.get('video_info', {})
        classification_data = result.get('classification_data', {})
        
        # Format the results for display with all available analytics
        formatted_result = {
            'bias_analysis': {
                'predicted_bias': bias_prediction.get('predicted_bias', 'unknown'),
                'confidence': bias_prediction.get('confidence', 0.0),
                'probabilities': bias_prediction.get('probabilities', {}),
                'model_version': bias_prediction.get('model_version', 'unknown'),
                'features_used': bias_prediction.get('features_used', []),
                'source_known': bias_prediction.get('source_known', False),
                'source_bias_info': bias_prediction.get('source_bias_info', {}),
                'fallback_used': bias_prediction.get('fallback_used', False),
                'confidence_threshold': bias_prediction.get('confidence_threshold', 0.6),
                'video_info': {
                    'title': video_info.get('title', 'Unknown'),
                    'channel': video_info.get('uploader', 'Unknown'),
                    'description': video_info.get('description', '')[:200] + '...' if len(video_info.get('description', '')) > 200 else video_info.get('description', ''),
                    'duration': video_info.get('duration', 0),
                    'view_count': video_info.get('view_count', 0),
                    'upload_date': video_info.get('upload_date', 'Unknown'),
                    'language': video_info.get('language', 'Unknown'),
                    'tags': video_info.get('tags', [])
                },
                'classification_data': {
                    'text_length': len(classification_data.get('text', '')),
                    'tags_text': classification_data.get('tags', ''),
                    'heading': classification_data.get('heading', ''),
                    'source': classification_data.get('source', '')
                },
                'analysis_timestamp': result.get('analysis_timestamp', '')
            },
            'keywords': result.get('keywords', []),
            'recommendations': result.get('recommendations', [])
        }

        return jsonify(formatted_result)
        
    except Exception as e:
        return jsonify({'error': f'Analysis failed: {str(e)}'})

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
