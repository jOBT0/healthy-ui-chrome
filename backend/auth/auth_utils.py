import os
import jwt
from datetime import datetime, timedelta, timezone
from functools import wraps
from flask import request, jsonify


ACCESS_TOKEN_EXPIRE_MIN = 15
REFRESH_TOKEN_EXPIRE_DAYS = 30
JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-key")
JWT_ALGO = "HS256"

# TOKEN GENERATION
def generate_access_token(user_id: str) -> str:
    """Generate a short-lived JWT access token."""
    payload = {
        "user_id": user_id,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MIN),
        "type": "access"
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGO)

def generate_refresh_token(user_id: str) -> str:
    """Generate a long-lived refresh token."""
    payload = {
        "user_id": user_id,
        "exp": datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
        "type": "refresh"
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGO)

# TOKEN DECODING
def decode_token(token: str) -> dict | None:
    """Decode JWT and return payload, returning None if invalid or expired."""
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGO])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

# DECORATOR FOR PROTECTED ROUTES
def token_required(f):
    """Protect a route with JWT."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", None)
        if auth_header is None:
            return jsonify({"error": "Missing Authorization header"}), 401

        # Expected format: Bearer <token>
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({"error": "Invalid auth header format"}), 401

        token = parts[1]
        payload = decode_token(token)
        if payload is None:
            return jsonify({"error": "Invalid or expired token"}), 401

        # Pass user_id into the route function
        return f(payload["user_id"], *args, **kwargs)

    return wrapper
