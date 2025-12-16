from flask import Flask, jsonify, request
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

from app_domain.user import store_session_id
from app_domain.video_log import (
    create_video_log_entry,
    list_video_logs,
    count_video_logs
)
from adaptors.external_api.factcheck import fetch_claims
from adaptors.external_api.youtube import fetch_details, fetch_relevant_transcript
from services.keyword_extraction import extract_video_id, extract_claims
from services.fact_eval_routes import bp as fact_eval_bp

app = Flask(__name__)

# Register blueprints
app.register_blueprint(fact_eval_bp)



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
            "/api/youtube/factcheck?video_id=<video_id>",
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

@app.post("/api/youtube/factcheck")
def factcheck_from_transcript():
    data = request.get_json(silent=True) or {}
    transcript = data.get("transcript", "")
    video_id = data.get("video_id")

    if not transcript or len(transcript) < 200:
        return jsonify({
            "video_id": video_id,
            "claims": [],
            "fact_checks": {},
            "transcript_used": False,
            "error": "Transcript not ready"
        })

    claims = extract_claims(transcript, max_claims=8)
    fact_checks = fetch_claims(claims)

    return jsonify({
        "video_id": video_id,
        "claims": claims,
        "fact_checks": fact_checks,
        "transcript_used": True
    })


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
    qs = [q.strip() for q in queries.split(",") if q.strip()] if queries else []
    
    if not qs:
        return jsonify({"error": "At least one query is required. Use ?queries=query1,query2"}), 400
    
    try:
        results = fetch_claims(qs)
        return jsonify(results)
    except RuntimeError as e:
        # API key missing
        return jsonify({
            "error": "Fact-check API not configured",
            "message": str(e),
            "hint": "Set GOOGLE_API_KEY environment variable to enable fact-checking"
        }), 503
    except Exception as e:
        return jsonify({
            "error": "Failed to fetch fact-checks",
            "details": str(e)
        }), 500


@app.post("/api/session")
def create_session():
    payload = request.get_json(silent=True) or {}
    session_id = payload.get("session_id")

    if not isinstance(session_id, str):
        return jsonify({"error": "session_id is required"}), 400

    try:
        user = store_session_id(session_id)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e: 
        return jsonify({"error": "Failed to store session", "details": str(e)}), 500

    return jsonify({"session_id": user.id, "timestamp": user.timestamp}), 201


@app.get("/api/video_log/<session_id>")
def get_video_logs(session_id: str):
    if not isinstance(session_id, str):
        return jsonify({"error": "session_id must be a string"}), 400

    limit_param = request.args.get("limit")
    limit: int | None = None
    if limit_param is not None:
        try:
            limit_value = int(limit_param)
        except ValueError as exc:
            return jsonify({"error": "limit must be a positive integer"}), 400
        if limit_value <= 0:
            return jsonify({"error": "limit must be greater than zero"}), 400
        limit = limit_value

    try:
        logs = list_video_logs(session_id, limit=limit)
        total_count = count_video_logs(session_id)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Failed to retrieve video logs", "details": str(e)}), 500

    return jsonify({
        "session_id": session_id,
        "count": total_count,
        "youtube_urls": [
            {
                "id": log.id,
                "youtube_url": log.youtube_url,
                "timestamp": log.timestamp,
            }
            for log in logs
        ]
    })


@app.post("/api/video_log")
def create_video_log():
    payload = request.get_json(silent=True) or {}
    session_id = payload.get("session_id")
    youtube_url = payload.get("youtube_url")
    timestamp = payload.get("timestamp") # optional, can be None

    if not isinstance(session_id, str) or not isinstance(youtube_url, str):
        return jsonify({"error": "session_id and youtube_url are required"}), 400

    try:
        log = create_video_log_entry(session_id=session_id, youtube_url=youtube_url, timestamp=timestamp)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as e:
        return jsonify({"error": "Failed to store video log", "details": str(e)}), 500

    return (
        jsonify(
            {
                "id": log.id,
                "session_id": log.session_id,
                "youtube_url": log.youtube_url,
                "timestamp": log.timestamp,
            }
        ),
        201,
    )


@app.get("/api/user/<session_id>/video_count")
def get_video_count(session_id: str):
    if not isinstance(session_id, str):
        return jsonify({"error": "session_id must be a string"}), 400

    try:
        count = count_video_logs(session_id)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:  # pylint: disable=broad-except
        return jsonify({"error": "Failed to retrieve count", "details": str(exc)}), 500

    return jsonify({"session_id": session_id, "count": count})

if __name__ == "__main__":
    # IMPORTANT: keep this process running in this terminal
    app.run(debug=True)  # http://127.0.0.1:5000
