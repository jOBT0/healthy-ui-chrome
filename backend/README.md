
# Healthy UI Backend (Go to Python Migration)

This is the backend service for the **Healthy UI Chrome** project, implemented in **Flask (Python)**.  
It provides REST APIs that return various functionality that will then be consumed by the Chrome Extension frontend and user portal fronted 
This backend can be used standalone for testing or integrated with the Chrome Extension frontend.

---

## Features Implemented

..NOTE These are work in progress endpoints, and may not be needed for further work in V2 

- **Health Check Endpoint** (`/healthz`)  
  Returns a simple `"ok"` message to confirm the backend is running.

- **YouTube Data API (Mocked)** (`/api/youtube?ids=<video_ids>`)  
  Accepts a comma-separated list of YouTube video IDs and returns mocked statistics and titles.  
  *(This version uses placeholder data — no API keys required.)*

- **News Headlines API (Mocked)** (`/api/news?queries=<topics>`)  
  Accepts a comma-separated list of topics and returns mocked news headlines for each topic.

- **Fact-Check API (Mocked)** (`/api/factcheck?queries=<topics>`)  
  Accepts a comma-separated list of topics and returns mocked fact-check results.

---

## Getting started 

