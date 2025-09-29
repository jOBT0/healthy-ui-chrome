# PythonChromeExtension

This folder contains the **Python-only** path of Healthy UI:
- A lightweight **Flask** backend that exposes REST APIs
- The **React Chrome Extension** that can call these APIs

No Docker is required. Everything runs locally with Python + Node.

---

## Folder Layout

```
PythonChromeExtension/
├─ extension-react/             # Chrome extension (React)
│ ├─ src/                       # TS/JS source
│ ├─ public/                    # static assets
│ ├─ package.json
│ └─ (build output: dist/)
└─ flask_app/                   # Flask backend (Python)
├─ app.py                       # Flask app entry (mock endpoints supported)
├─ healthy_ui_backend/          # Python modules (e.g., youtube.py, news.py, factcheck.py, bridge.py)
├─ tests/                       # pytest tests 
├─ requirements.txt
└─ README.md                    # Backend-specific README (how to run & API examples)
```
> The **Go** and **cgo bridge** code lives separately under `GoChromeExtension/` in the repo root.

---

## Quick Start

### 1) Backend (Flask, mock mode)
```
cd PythonChromeExtension/flask_app
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app.py
# Runs at http://127.0.0.1:5000
```

Test endpoints
```
curl -s http://127.0.0.1:5000/healthz ; echo
curl -s "http://127.0.0.1:5000/api/youtube?ids=dQw4w9WgXcQ" | jq .
curl -s "http://127.0.0.1:5000/api/news?queries=climate,health" | jq .
curl -s "http://127.0.0.1:5000/api/factcheck?queries=global%20warming" | jq .
These are mocked for a stable demo; no real API keys needed.
```
To enable real calls in the future, turn off mock mode and provide valid keys (YouTube/News/FactCheck).

### 2) Chrome Extension (React)
```
cd PythonChromeExtension/extension-react
npm install
npm run build

# Chrome → Extensions → Developer Mode → Load unpacked → select ./dist
```


