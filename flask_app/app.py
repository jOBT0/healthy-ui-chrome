import os
from flask import Flask, request, jsonify

app = Flask(__name__)
MOCK_MODE = os.getenv("MOCK_MODE") == "1"

# ---- Mock payloads ----
MOCK_YT = {
    "videos": [
        {"id": "dQw4w9WgXcQ", "title": "Sample Video", "statistics": {"viewCount": "12345"}}
    ]
}
MOCK_NEWS = {
    "climate": [{"title": "Climate headline 1"}, {"title": "Climate headline 2"}],
    "health": [{"title": "Health headline 1"}],
}
MOCK_FACT = {
    "global warming": [{"text": "Sample fact-check claim", "publisher": "Example.org"}]
}

# Real handlers (import only when not mocking)
if not MOCK_MODE:
    from healthy_ui_backend.youtube import fetch_details, fetch_relevant_transcript
    from healthy_ui_backend.news import fetch_headlines
    from healthy_ui_backend.factcheck import fetch_claims

@app.get("/api/youtube")
def api_youtube():
    ids = request.args.get("ids", "").split(",") if request.args.get("ids") else []
    if MOCK_MODE:
        # Optional: tailor by ids if provided
        return jsonify(MOCK_YT)
    return jsonify(fetch_details(ids))

@app.get("/api/youtube/transcript")
def api_yt_transcript():
    ids = request.args.get("ids", "").split(",") if request.args.get("ids") else []
    if MOCK_MODE:
        return jsonify({"dQw4w9WgXcQ": [{"text": "Hello from mock transcript"}]})
    return jsonify(fetch_relevant_transcript(ids))

@app.get("/api/news")
def api_news():
    queries = request.args.get("queries", "").split(",") if request.args.get("queries") else []
    if MOCK_MODE:
        # filter to only requested keys if present
        if queries:
            return jsonify({q: MOCK_NEWS.get(q, []) for q in queries})
        return jsonify(MOCK_NEWS)
    return jsonify(fetch_headlines(queries))

@app.get("/api/factcheck")
def api_factcheck():
    queries = request.args.get("queries", "").split(",") if request.args.get("queries") else []
    if MOCK_MODE:
        if queries:
            return jsonify({q: MOCK_FACT.get(q, []) for q in queries})
        return jsonify(MOCK_FACT)
    return jsonify(fetch_claims(queries))

if __name__ == "__main__":
    app.run(debug=True)
