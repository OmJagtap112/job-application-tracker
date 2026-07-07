from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token

from app.extensions import db
from app.models import User

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@bp.post("/register")
def register():
    data = request.get_json(force=True) or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify(error="email and password are required"), 400
    if len(password) < 6:
        return jsonify(error="password must be at least 6 characters"), 400
    if User.query.filter_by(email=email).first():
        return jsonify(error="a user with that email already exists"), 409

    user = User(email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    token = create_access_token(identity=str(user.id))
    return jsonify(access_token=token, user_id=user.id, email=user.email), 201


@bp.post("/login")
def login():
    data = request.get_json(force=True) or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify(error="invalid email or password"), 401

    token = create_access_token(identity=str(user.id))
    return jsonify(access_token=token, user_id=user.id, email=user.email), 200
