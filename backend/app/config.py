import os
from datetime import timedelta


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "dev-jwt-secret")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=7)

    # Defaults to a local SQLite file so the app runs with zero external
    # services. Set DATABASE_URL to a postgresql:// URI to use Postgres
    # instead (recommended if you ever deploy this for real use).
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///" + os.path.join(os.path.dirname(os.path.dirname(__file__)), "tracker.db")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Follow-up reminder thresholds, in days, keyed by current status.
    # e.g. if an application has been "applied" for 14+ days with no
    # update, flag it as due for a follow-up.
    REMINDER_THRESHOLDS = {
        "applied": 14,
        "oa": 7,
        "interview": 5,
    }
