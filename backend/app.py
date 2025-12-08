from flask import Flask, jsonify, request
from auth.auth_routes import auth_bp
from app_domain.user import store_session_id
from app_domain.video_log import (
    create_video_log_entry,
    list_video_logs,
    count_video_logs
)
from auth.auth_utils import token_required
from services.bias_analyzer_service import analyze_bias as analyze_bias_content, result_to_dict

app = Flask(__name__)

app.register_blueprint(auth_bp, url_prefix="/api/auth")



#########################################################
# GENERAL GETTING STARTED STRUCTURE
#
#   you can run this python app in a generic venv, with the database supplied by docker
#
#
#   create a route here, HTTP API layer for GET/POST request info
#
#   the route is thin, just calls into app domain layer
#   the app domain layer handles USE CASES, we are following a very simple Domain Driven Design (DDD) pattern here, (informally)
#
#   so you might create a route like 'user/create'
#   create 'use cases' around the user domain, inside 'app_domain/'
#
#   inside app_domain/user.py create generic functions like 'create_new_user()', save_user_data() etc
#
#   from here, you can call into other services, database layers via the DAO, external APIs
#
#  there is no need to be overly formal, if your goal is to just look up user info and return it, there is no need to create an additional service layer piece
#  unless the logic starts to get complex, or needs to be reused across multiple routes / domains etc
#
#
##########################################################


# @todo move routes to blueprints (BP might be overkill) in separate files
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

@app.get("/api/video_log")
@token_required
def get_video_logs(user_id: str):
    """
    List video logs for the authenticated user.
    Optional query param: ?limit=<int>
    """
    limit_param = request.args.get("limit")
    limit: int | None = None

    if limit_param is not None:
        try:
            limit_value = int(limit_param)
        except ValueError:
            return jsonify({"error": "limit must be a positive integer"}), 400

        if limit_value <= 0:
            return jsonify({"error": "limit must be greater than zero"}), 400

        limit = limit_value

    try:
        logs = list_video_logs(user_id, limit=limit)
        total_count = count_video_logs(user_id)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        return jsonify(
            {"error": "Failed to retrieve video logs", "details": str(exc)}
        ), 500

    return jsonify({
        "user_id": user_id,
        "count": total_count,
        "youtube_urls": [
            {
                "id": log.id,
                "youtube_url": log.youtube_url,
                "timestamp": log.timestamp,
            }
            for log in logs
        ],
    })

@app.post("/api/video_log")
@token_required
def create_video_log(user_id: str):
    """
    Create a new video log for the authenticated user.
    Body: { "youtube_url": "...", "timestamp": "ISO8601" (optional) }
    """
    payload = request.get_json(silent=True) or {}
    youtube_url = payload.get("youtube_url")
    timestamp = payload.get("timestamp")

    if not isinstance(youtube_url, str):
        return jsonify({"error": "youtube_url is required"}), 400

    try:
        log = create_video_log_entry(
            user_id=user_id,
            youtube_url=youtube_url,
            timestamp=timestamp,
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        return jsonify(
            {"error": "Failed to store video log", "details": str(exc)}
        ), 500

    return (
        jsonify(
            {
                "id": log.id,
                "user_id": log.user_id,
                "youtube_url": log.youtube_url,
                "timestamp": log.timestamp,
            }
        ),
        201,
    )

@app.get("/api/user/video_count")
@token_required
def get_video_count(user_id: str):
    """
    Return the total number of logs for the authenticated user.
    """
    try:
        count = count_video_logs(user_id)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        return jsonify(
            {"error": "Failed to retrieve count", "details": str(exc)}
        ), 500

    return jsonify({"user_id": user_id, "count": count})


@app.post("/api/bias-analyzer")
@token_required
def api_bias_analyzer(user_id: str):
    """
    Analyze text content for political bias and sensitive topics.
    
    Body: { "text": "content to analyze" }
    
    Returns:
    {
        "politicalLeaning": "left" | "right" | "neutral",
        "intensity": "mild" | "strong" | "extreme",
        "explanation": "...",
        "sensitiveTopics": ["Depression / Mental Health", ...],
        "suggestion": {
            "title": "...",
            "url": "...",
            "description": "...",
            "leaning": "left" | "right" | "neutral"
        } | null
    }
    """
    payload = request.get_json(silent=True) or {}
    text = payload.get("text")

    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "text is required and must be a non-empty string"}), 400

    try:
        result = analyze_bias_content(text)
        return jsonify(result_to_dict(result))
    except Exception as exc:
        return jsonify(
            {"error": "Failed to analyze content", "details": str(exc)}
        ), 500


if __name__ == "__main__":
    # IMPORTANT: keep this process running in this terminal
    app.run(debug=True)  # http://127.0.0.1:5000
