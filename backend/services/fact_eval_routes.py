from flask import Blueprint, request, jsonify
from services.keyword_extraction import extract_claims, extract_video_id
from services.fact_eval import evaluate_claims, compute_unified_video_score

bp = Blueprint("fact_eval", __name__, url_prefix="/api")


@bp.route("/evaluate_video", methods=["POST"])
def evaluate_video():
    payload = request.get_json(silent=True) or {}
    transcript = payload.get("transcript", "") or ""
    video_id = payload.get("video_id", "") or payload.get("id", "")

    claims = []
    if transcript:
        claims = extract_claims(transcript, max_claims=30)
    else:
        title = payload.get("title", "")
        desc = payload.get("description", "")
        combined = " ".join([title or "", desc or ""]).strip()
        if combined:
            claims = extract_claims(combined, max_claims=20)

    claim_results = evaluate_claims(claims)
    overall = compute_unified_video_score(claim_results)

    return jsonify({
        "video_id": extract_video_id(video_id) or None,
        "overall_score": overall["overall_score"],
        "num_claims": overall["num_claims"],
        "claims": claim_results
    })
