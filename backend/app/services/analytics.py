"""
Funnel analytics for a user's job applications.

The interesting problem here isn't the CRUD — it's turning a list of
status-change timestamps into useful conversion-rate and time-in-stage
numbers, the same way a product analytics dashboard would.
"""

from collections import defaultdict
from statistics import mean

from app.models import Application, StatusHistory


def compute_overview(user_id):
    apps = Application.query.filter_by(user_id=user_id).all()
    total = len(apps)

    if total == 0:
        return {
            "total_applications": 0,
            "status_breakdown": {},
            "response_rate": None,
            "interview_rate": None,
            "offer_rate": None,
            "avg_days_to_first_response": None,
            "by_source": {},
        }

    status_breakdown = defaultdict(int)
    for a in apps:
        status_breakdown[a.status] += 1

    # "Responded" = anything past pure "applied" (oa, interview, offer,
    # rejected all count — ghosted/withdrawn don't, since there was no
    # response from the company).
    responded_statuses = {"oa", "interview", "offer", "rejected"}
    responded = sum(1 for a in apps if a.status in responded_statuses)
    reached_interview = sum(
        1 for a in apps if a.status in {"interview", "offer"}
        or _ever_reached(a.id, "interview")
    )
    got_offer = status_breakdown.get("offer", 0)

    response_rate = round(responded / total * 100, 1)
    interview_rate = round(reached_interview / total * 100, 1)
    offer_rate = round(got_offer / total * 100, 1)

    avg_days = _avg_days_applied_to_first_response(apps)

    by_source = defaultdict(lambda: {"total": 0, "responded": 0})
    for a in apps:
        key = a.source or "unknown"
        by_source[key]["total"] += 1
        if a.status in responded_statuses:
            by_source[key]["responded"] += 1

    source_stats = {
        src: {
            "total": v["total"],
            "response_rate": round(v["responded"] / v["total"] * 100, 1) if v["total"] else 0,
        }
        for src, v in by_source.items()
    }

    return {
        "total_applications": total,
        "status_breakdown": dict(status_breakdown),
        "response_rate": response_rate,
        "interview_rate": interview_rate,
        "offer_rate": offer_rate,
        "avg_days_to_first_response": avg_days,
        "by_source": source_stats,
    }


def _ever_reached(application_id, status):
    return (
        StatusHistory.query.filter_by(application_id=application_id, status=status).first()
        is not None
    )


def _avg_days_applied_to_first_response(apps):
    deltas = []
    for a in apps:
        first_response = (
            StatusHistory.query.filter(
                StatusHistory.application_id == a.id,
                StatusHistory.status != "applied",
            )
            .order_by(StatusHistory.changed_at.asc())
            .first()
        )
        if first_response:
            delta = (first_response.changed_at.date() - a.applied_date).days
            if delta >= 0:
                deltas.append(delta)

    return round(mean(deltas), 1) if deltas else None
