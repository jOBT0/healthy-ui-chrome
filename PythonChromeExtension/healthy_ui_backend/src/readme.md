
# Healthy UI Backend (Go to Python Migration)

This is the backend service for the **Healthy UI Chrome** project, implemented in **Flask (Python)**.  
It provides REST APIs that return data related to YouTube statistics, news headlines, and fact-check results.  
This backend can be used standalone for testing or integrated with the Chrome Extension frontend.

---

## Features Implemented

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

## Example Usage

Make sure the virtual environment is activated:

```bash
source .venv/bin/activate
```

## Run the backend:

```python app.py```

Expected output:

``` * Running on http://127.0.0.1:5000```

Test the endpoints:

```curl -s http://127.0.0.1:5000/healthz
# Output: ok

curl -s http://127.0.0.1:5000/
# Lists all available endpoints

curl -s "http://127.0.0.1:5000/api/youtube?ids=dQw4w9WgXcQ" | jq .
curl -s "http://127.0.0.1:5000/api/news?queries=climate,health" | jq .
curl -s "http://127.0.0.1:5000/api/factcheck?queries=global%20warming" | jq .
```

## API Reference
```GET /healthz```
Checks if the backend is running.

```GET /```
Lists available endpoints.

```GET /api/youtube```
Parameters:

- `ids`: Comma-separated YouTube video IDs.

Returns mocked video data.

`GET /api/news`
Parameters:

- `queries`: Comma-separated topics.

Returns mocked news headlines.

`GET /api/factcheck`
Parameters:

- `queries`: Comma-separated topics.

Returns mocked fact-check results.
