# create_db.py
"""
Small CLI helpers for DB lifecycle tasks:
- create tables
- drop tables (destructive)
- optionally seed an admin user from environment variables
"""

import os
import argparse
from datetime import datetime

from werkzeug.security import generate_password_hash

from app import app           # uses Config + db.init_app(app)
from models import db
from models.users import Users1

def create_tables() -> None:
    """Create all tables defined by SQLAlchemy models."""
    # Needs app context so SQLAlchemy knows which app/db to use
    with app.app_context():
        db.create_all()
        print("Tables created.")

def drop_tables() -> None:
    """Drop all tables (irreversible in SQLite without backups)."""
    with app.app_context():
        db.drop_all()
        print("Tables dropped.")

def seed_admin_from_env() -> None:
    """
    Create an initial admin user from env vars:
    ADMIN_USERNAME, ADMIN_PASSWORD, ADMIN_ROLE (defaults to 'admin').
    Skips if username/password are missing or user already exists.
    """
    username = os.getenv("ADMIN_USERNAME")
    password = os.getenv("ADMIN_PASSWORD")
    role = os.getenv("ADMIN_ROLE", "admin")

    if not username or not password:
        print("Skipped admin seeding: set ADMIN_USERNAME and ADMIN_PASSWORD in your environment or .env")
        return

    with app.app_context():
        # Avoid duplicate admin creation
        existing = Users1.query.filter_by(username=username).first()
        if existing:
            print(f"Admin '{username}' already exists. Skipping.")
            return

        # Store hashed password for safety; login code supports hashed or plain.
        hashed = generate_password_hash(password)
        admin = Users1(username=username, password=hashed, role=role)
        db.session.add(admin)
        db.session.commit()
        print(f"Admin '{username}' created.")

def main() -> None:
    """Parse CLI flags and run the requested DB actions."""
    parser = argparse.ArgumentParser(description="DB utilities")
    parser.add_argument("--create", action="store_true", help="Create tables")
    parser.add_argument("--drop", action="store_true", help="Drop all tables (dangerous)")
    parser.add_argument("--seed-admin", action="store_true", help="Seed admin from env")
    parser.add_argument("--seed-inventory", action="store_true", help="Seed sample inventory")  # flag present; seeding not implemented here
    args = parser.parse_args()

    print("Seeder DB URI:", app.config["SQLALCHEMY_DATABASE_URI"])  # quick visibility of target DB

    if args.drop:
        drop_tables()
    # Default behavior: if no flags are given, create tables.
    if args.create or (not any([args.drop, args.seed_admin])):
        create_tables()
    if args.seed_admin:
        seed_admin_from_env()

if __name__ == "__main__":
    main()
