from datetime import datetime, date

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.extensions import db
from app.models import Application, StatusHistory, STATUSES

bp = Blueprint("applications", __name__, url_prefix="/api/applications")


@bp.get("")
@jwt_required()
def list_applications():
    user_id = int(get_jwt_identity())

    status_filter = request.args.get("status")
    overdue_only = request.args.get("overdue_only", "false").lower() == "true"

    query = Application.query.filter_by(user_id=user_id)
    if status_filter:
        query = query.filter_by(status=status_filter)

    apps = query.order_by(Application.applied_date.desc()).all()
    thresholds = current_app.config["REMINDER_THRESHOLDS"]

    result = [a.to_dict(thresholds) for a in apps]
    if overdue_only:
        result = [a for a in result if a["is_overdue"]]

    return jsonify(result)


@bp.post("")
@jwt_required()
def create_application():
    user_id = int(get_jwt_identity())
    data = request.get_json(force=True) or {}

    company = data.get("company", "").strip()
    role = data.get("role", "").strip()
    if not company or not role:
        return jsonify(error="company and role are required"), 400

    applied_date_str = data.get("applied_date")
    applied_date = (
        datetime.strptime(applied_date_str, "%Y-%m-%d").date()
        if applied_date_str else date.today()
    )

    app_obj = Application(
        user_id=user_id,
        company=company,
        role=role,
        job_url=data.get("job_url"),
        source=data.get("source"),
        salary_range=data.get("salary_range"),
        notes=data.get("notes"),
        status="applied",
        applied_date=applied_date,
        last_status_change=datetime.utcnow(),
    )
    db.session.add(app_obj)
    db.session.flush()

    db.session.add(StatusHistory(application_id=app_obj.id, status="applied"))
    db.session.commit()

    return jsonify(app_obj.to_dict(current_app.config["REMINDER_THRESHOLDS"])), 201


@bp.patch("/<int:app_id>")
@jwt_required()
def update_application(app_id):
    user_id = int(get_jwt_identity())
    app_obj = Application.query.filter_by(id=app_id, user_id=user_id).first()
    if not app_obj:
        return jsonify(error="application not found"), 404

    data = request.get_json(force=True) or {}

    new_status = data.get("status")
    if new_status:
        if new_status not in STATUSES:
            return jsonify(error=f"status must be one of {STATUSES}"), 400
        if new_status != app_obj.status:
            app_obj.status = new_status
            app_obj.last_status_change = datetime.utcnow()
            db.session.add(StatusHistory(application_id=app_obj.id, status=new_status))

    for field in ["company", "role", "job_url", "source", "salary_range", "notes"]:
        if field in data:
            setattr(app_obj, field, data[field])

    db.session.commit()
    return jsonify(app_obj.to_dict(current_app.config["REMINDER_THRESHOLDS"]))


@bp.delete("/<int:app_id>")
@jwt_required()
def delete_application(app_id):
    user_id = int(get_jwt_identity())
    app_obj = Application.query.filter_by(id=app_id, user_id=user_id).first()
    if not app_obj:
        return jsonify(error="application not found"), 404

    db.session.delete(app_obj)
    db.session.commit()
    return jsonify(message="deleted"), 200


@bp.get("/<int:app_id>/history")
@jwt_required()
def application_history(app_id):
    user_id = int(get_jwt_identity())
    app_obj = Application.query.filter_by(id=app_id, user_id=user_id).first()
    if not app_obj:
        return jsonify(error="application not found"), 404

    return jsonify([
        {"status": h.status, "changed_at": h.changed_at.isoformat()}
        for h in app_obj.history
    ])
