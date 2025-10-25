from flask import Flask, jsonify, request

app = Flask(__name__)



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

if __name__ == "__main__":
    # IMPORTANT: keep this process running in this terminal
    app.run(debug=True)  # http://127.0.0.1:5000
