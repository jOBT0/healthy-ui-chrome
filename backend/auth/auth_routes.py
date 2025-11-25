from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

from adaptors.repository.entities.user.dao import UserDAO
from adaptors.repository.engine import SessionLocal
from auth.auth_utils import (
    generate_access_token,
    generate_refresh_token
)
from auth.auth_utils import decode_token

auth_bp = Blueprint("auth", __name__)

@auth_bp.post("/register")
def register():
    data = request.get_json()

    email = data.get("email")
    password = data.get("password")

    # Validate email format
    if not email or "@" not in email:
        return jsonify({"error": "Invalid email"}), 400

    # Validate password strength
    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters long"}), 400
    if password.isdigit() or password.isalpha():
        return jsonify({"error": "Password must include letters and numbers"}), 400

    with SessionLocal() as session:
        dao = UserDAO(session)

        # Correct method name
        if dao.get_user_by_email(email):
            return jsonify({"error": "Email already exists"}), 409

        password_hash = generate_password_hash(password)
        user = dao.create_user(email, password_hash)

        return jsonify({
            "message": "User created",
            "user_id": user.id,
            "email": user.email,
        }), 201

@auth_bp.post("/login")
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"error": "Email and password required"}), 400

    from adaptors.repository.engine import SessionLocal

    with SessionLocal() as session:
        dao = UserDAO(session)
        user = dao.get_user_by_email(email)

        if user is None:
            return jsonify({"error": "Invalid credentials"}), 401

        if not check_password_hash(user.password_hash, password):
            return jsonify({"error": "Invalid credentials"}), 401

        access_token = generate_access_token(user.id)
        refresh_token = generate_refresh_token(user.id)

        return jsonify({
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user_id": user.id,
            "email": user.email,
        })

@auth_bp.post("/refresh")
def refresh():
    data = request.get_json()
    token = data.get("refresh_token")

    if not token:
        return jsonify({"error": "Missing refresh token"}), 400

    payload = decode_token(token)
    if payload is None or payload.get("type") != "refresh":
        return jsonify({"error": "Invalid or expired refresh token"}), 401

    user_id = payload["user_id"]
    new_access = generate_access_token(user_id)

    return jsonify({
        "access_token": new_access
    })

