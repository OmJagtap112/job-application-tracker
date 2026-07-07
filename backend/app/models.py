from datetime import datetime, date

from werkzeug.security import generate_password_hash, check_password_hash

from app.extensions import db

# Valid statuses, in the order they'd typically occur through a funnel.
# Kept as a plain list (not a DB enum) so adding a new status later is a
# one-line change, not a migration.
STATUSES = ["applied", "oa", "interview", "offer", "rejected", "ghosted", "withdrawn"]


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    applications = db.relationship("Application", backref="user", lazy="dynamic")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)

    company = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(255), nullable=False)
    job_url = db.Column(db.Text, nullable=True)
    source = db.Column(db.String(64), nullable=True)  # referral / linkedin / cold / careers_page
    salary_range = db.Column(db.String(64), nullable=True)
    notes = db.Column(db.Text, nullable=True)

    status = db.Column(db.String(32), default="applied", nullable=False)
    applied_date = db.Column(db.Date, default=date.today, nullable=False)
    last_status_change = db.Column(db.DateTime, default=datetime.utcnow)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    history = db.relationship(
        "StatusHistory", backref="application", lazy="dynamic",
        order_by="StatusHistory.changed_at",
        cascade="all, delete-orphan",
    )

    def days_since_last_update(self):
        return (datetime.utcnow() - self.last_status_change).days

    def is_overdue(self, thresholds):
        threshold = thresholds.get(self.status)
        if threshold is None:
            return False  # terminal statuses (offer/rejected/ghosted/withdrawn) never nag
        return self.days_since_last_update() >= threshold

    def to_dict(self, thresholds=None):
        return {
            "id": self.id,
            "company": self.company,
            "role": self.role,
            "job_url": self.job_url,
            "source": self.source,
            "salary_range": self.salary_range,
            "notes": self.notes,
            "status": self.status,
            "applied_date": self.applied_date.isoformat(),
            "last_status_change": self.last_status_change.isoformat(),
            "days_since_last_update": self.days_since_last_update(),
            "is_overdue": self.is_overdue(thresholds) if thresholds else False,
        }


class StatusHistory(db.Model):
    """
    Every status transition an application goes through, timestamped.
    This is what makes funnel analytics (e.g. "average days from applied
    to first interview") possible — without it you'd only ever know the
    *current* status, not how long each stage took.
    """

    __tablename__ = "status_history"

    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey("applications.id"), nullable=False, index=True)
    status = db.Column(db.String(32), nullable=False)
    changed_at = db.Column(db.DateTime, default=datetime.utcnow)
