"""
Quick, zero-fuss database setup for local (non-Docker) development.

Creates all tables directly via SQLAlchemy metadata — no migration
history needed. Fine for local dev / a fresh SQLite file. If you
later move to Postgres for a real deployment, switch to
`flask db init / migrate / upgrade` instead so you get proper
migration history.

Usage:
    python init_db.py
"""

from app import create_app
from app.extensions import db

app = create_app()

with app.app_context():
    db.create_all()
    print(f"Tables created at: {app.config['SQLALCHEMY_DATABASE_URI']}")
