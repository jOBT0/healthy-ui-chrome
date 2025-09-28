# YouTube Bias Analysis Testing Interface

A Flask web application for testing the YouTube Bias Analysis and Recommendation API.

## Features

- **Bias Analysis**: Analyze political bias of YouTube videos
- **Keyword Extraction**: Extract relevant keywords from video content
- **Opposing Recommendations**: Get video recommendations from opposing political perspectives
- **Modern UI**: Clean, responsive web interface

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Environment Variables

Set your YouTube API key:

```bash
# On Windows
set YOUTUBE_API_KEY=your_api_key_here

# On macOS/Linux
export YOUTUBE_API_KEY=your_api_key_here
```

### 3. Run the Application

```bash
python app.py
```

The application will be available at: `http://localhost:5000`

## Usage

1. **Open the web interface** in your browser
2. **Enter a YouTube URL** in the input field
3. **Click "Analyze Video"** to start the analysis
4. **View results** including:
   - Bias prediction and confidence
   - Video information (title, channel, description)
   - Extracted keywords
   - Opposing perspective recommendations

## API Endpoints

- `GET /` - Main web interface
- `POST /analyze` - Analyze YouTube video and get recommendations
- `GET /health` - Health check endpoint

## Example Response

```json
{
  "bias_analysis": {
    "predicted_bias": "right",
    "confidence": 0.85,
    "video_info": {
      "title": "Video Title",
      "channel": "Channel Name",
      "description": "Video description..."
    }
  },
  "keywords": ["keyword1", "keyword2", "keyword3"],
  "recommendations": [
    {
      "video_id": "abc123",
      "url": "https://www.youtube.com/watch?v=abc123",
      "title": "Opposing Video Title",
      "channel_name": "Opposing Channel"
    }
  ]
}
```

## Troubleshooting

### No Recommendations Found
- Check if your YouTube API key is set correctly
- Verify the API key has sufficient quota
- Ensure the video is accessible and has sufficient content

### Analysis Errors
- Make sure the YouTube URL is valid and accessible
- Check that all required dependencies are installed
- Verify the source database is available

## Dependencies

- Flask 2.3.3
- YouTube Bias Analysis API (from parent directory)
- YouTube Data API v3 access
