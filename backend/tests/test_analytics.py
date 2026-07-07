from datetime import date, datetime, timedelta

import pytest

from app import create_app
from app.config import Config
from app.extensions import db
from app.models import User, Application, StatusHistory
from app.services.analytics import compute_overview


class TestConfig(Config):
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    TESTING = True


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


def _make_app(user_id, status, applied_days_ago, source="linkedin"):
    a = Application(
        user_id=user_id,
        company="TestCo",
        role="SDE",
        status=status,
        source=source,
        applied_date=date.today() - timedelta(days=applied_days_ago),
        last_status_change=datetime.utcnow(),
    )
    db.session.add(a)
    db.session.flush()
    db.session.add(StatusHistory(application_id=a.id, status="applied"))
    if status != "applied":
        db.session.add(StatusHistory(application_id=a.id, status=status))
    db.session.commit()
    return a


def test_empty_overview(app):
    with app.app_context():
        user = User(email="a@b.com")
        user.set_password("password123")
        db.session.add(user)
        db.session.commit()

        overview = compute_overview(user.id)
        assert overview["total_applications"] == 0
        assert overview["response_rate"] is None


def test_response_rate_calculation(app):
    with app.app_context():
        user = User(email="a@b.com")
        user.set_password("password123")
        db.session.add(user)
        db.session.commit()

        _make_app(user.id, "applied", 5)
        _make_app(user.id, "oa", 10)
        _make_app(user.id, "rejected", 20)

        overview = compute_overview(user.id)
        assert overview["total_applications"] == 3
        # 2 of 3 got a response (oa, rejected); "applied" alone hasn't
        assert overview["response_rate"] == pytest.approx(66.7, abs=0.1)
