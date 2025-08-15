from flask import Flask, jsonify, request

app = Flask(__name__)

@app.get("/")
def index():
    return jsonify({
        "ok": True,
        "service": "Healthy UI Backend",
        "endpoints": [
            "/healthz",
            "/api/youtube?ids=<ids>",
            "/api/news?queries=climate,health",
            "/api/factcheck?queries=global%20warming",
        ],
    })

@app.get("/healthz")
def healthz():
    return "ok", 200

@app.get("/api/youtube")
def api_youtube():
    # ignore ids, return canned data
    return jsonify({"videos": [
        {"id": "dQw4w9WgXcQ", "title": "Sample Video", "statistics": {"viewCount": "12345"}}
    ]})

@app.get("/api/news")
def api_news():
    queries = request.args.get("queries", "")
    qs = [q for q in queries.split(",") if q] if queries else []
    base = {
        "climate": [{"title": "Climate headline 1"}, {"title": "Climate headline 2"}],
        "health": [{"title": "Health headline 1"}],
    }
    return jsonify({q: base.get(q, []) for q in qs} if qs else base)

@app.get("/api/factcheck")
def api_factcheck():
    queries = request.args.get("queries", "")
    qs = [q for q in queries.split(",") if q] if queries else []
    base = {"global warming": [{"text": "Sample fact-check claim", "publisher": "Example.org"}]}
    return jsonify({q: base.get(q, []) for q in qs} if qs else base)

if __name__ == "__main__":
    # IMPORTANT: keep this process running in this terminal
    app.run(debug=True)  # http://127.0.0.1:5000
