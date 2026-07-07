from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.services.analytics import compute_overview

bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")


@bp.get("/overview")
@jwt_required()
def overview():
    user_id = int(get_jwt_identity())
    return jsonify(compute_overview(user_id))
