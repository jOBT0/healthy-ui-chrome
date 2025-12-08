# Healthy UI Chrome Extension - Usage Guide

This guide explains how to set up and use the Healthy UI Chrome Extension to analyze YouTube video transcripts for political bias and sensitive content.

---

## Prerequisites

Before using the extension, make sure the following services are running:

### 1. Start Docker (PostgreSQL Database)
```bash
# From the project root directory
docker compose up -d
```

### 2. Start the Flask Backend
```bash
# From the project root directory
source .venv/bin/activate
cd backend
python app.py
```

The backend should be running at `http://127.0.0.1:5000`

---

## Loading the Chrome Extension

1. Open Chrome and navigate to `chrome://extensions/`
2. Enable **Developer mode** (toggle in the top-right corner)
3. Click **Load unpacked**
4. Select the `extension/` folder from this project
5. Pin the extension by clicking the puzzle piece icon (🧩) in Chrome's toolbar and pinning "Healthy UI Control Panel"

---

## First-Time Setup: Create an Account

1. Click the **Healthy UI extension icon** to open the popup
2. Click the **account icon** (👤) in the top-right corner
3. Click **"Register"** to create a new account:
   - Enter your email address
   - Create a password (must be at least 8 characters with 1 uppercase letter and 1 number)
4. Click **Register** - you'll be automatically logged in

---

## Analyzing a YouTube Video for Bias

### Step 1: Navigate to a YouTube Video

Open any YouTube video that has captions/subtitles available. Most videos with spoken content have auto-generated or manual captions.

**Example:** `https://www.youtube.com/watch?v=VIDEO_ID`

### Step 2: Open the Extension

Click the **Healthy UI extension icon** in your Chrome toolbar to open the popup.

### Step 3: Go to Bias Analyzer

In the extension sidebar, click **"Bias Analyzer"** (the icon looks like a shield/policy icon).

### Step 4: Extract the Transcript

Click the **"Use Transcript"** button. The extension will:

1. Detect that you're on a YouTube video page
2. Automatically open the transcript panel on YouTube
3. Extract all the transcript text
4. Populate the text area with the transcript content

> **Note:** If you see an error like "Could not find transcript", the video may not have captions available.

### Step 5: Analyze the Content

Click the **"Analyze Content"** button. The extension will analyze the transcript for:

- **Political Bias**: Left-leaning, Right-leaning, or Neutral
- **Bias Intensity**: Mild, Strong, or Extreme
- **Sensitive Themes**: Depression, eating disorders, anxiety, substance use, etc.
- **Counterbalancing Suggestions**: Alternative news sources for a more balanced perspective

---

## Understanding the Results

### Political Bias
- **Left-leaning**: Content contains progressive/liberal indicators
- **Right-leaning**: Content contains conservative indicators
- **Neutral**: No significant bias or balanced perspectives

### Bias Intensity
- **Mild**: Few bias indicators, not overwhelming
- **Strong**: Multiple indicators, consider seeking alternative views
- **Extreme**: Highly one-sided perspective

### Sensitive Themes
The analyzer detects potentially sensitive topics including:
- Depression / Mental Health
- Eating Disorders
- Self-Harm
- Anxiety
- Substance Use

### Counterbalancing Suggestions
When strong or extreme bias is detected, the extension suggests alternative news sources:
- NPR (balanced)
- Reuters (neutral)
- AP News (neutral)
- The Atlantic (center-left)
- Wall Street Journal (center-right)

---

## Troubleshooting

### "Could not access the YouTube page"
- Make sure you're on a YouTube video page (`youtube.com/watch?v=...`)
- Reload the extension in `chrome://extensions/`

### "Please navigate to a YouTube video page first"
- The "Use Transcript" button only works on YouTube video pages

### "Could not find transcript"
- The video may not have captions available
- Try a different video with captions/subtitles

### "Could not analyze content. Please make sure you are logged in"
- Sign out and sign back in using the account icon
- Make sure the Flask backend is running

### Login fails with JSON error
- Make sure the Flask backend is running (`python app.py`)
- Make sure Docker PostgreSQL is running (`docker compose up -d`)

---

## Manual Analysis

You can also paste any text directly into the text area instead of using the transcript feature:

1. Copy text from any article, blog post, or document
2. Paste it into the "Content to Analyze" text area
3. Click "Analyze Content"

---

## Quick Reference

| Action | How To |
|--------|--------|
| Open extension | Click extension icon in Chrome toolbar |
| Sign in | Click account icon → Sign In |
| Analyze YouTube | Go to video → Open extension → Bias Analyzer → Use Transcript → Analyze Content |
| Manual analysis | Paste text → Analyze Content |
| Sign out | Click account icon → Sign Out |

---

## Support

If you encounter issues:

1. Check that Docker is running: `docker ps`
2. Check that the backend is running: `curl http://127.0.0.1:5000/healthz`
3. Reload the extension in `chrome://extensions/`
4. Check the browser console for errors (F12 → Console)

