# config.py
"""
Flask app configuration.

Loads environment variables (from a .env file if present), sets base paths,
ensures a local 'database/' folder exists, and defines DB/session settings.
"""

import os
from datetime import timedelta
from pathlib import Path

# Load .env if python-dotenv is installed; otherwise env vars come from OS
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

# Project base directory (this file's folder)
BASE_DIR = Path(__file__).resolve().parent


class Config:
    """Central config object used by Flask/app factory."""

    # Security: used to sign session cookies (set via env in production)
    SECRET_KEY = os.getenv("SECRET_KEY", "change-me")

    # Database: ensure a dedicated folder exists for SQLite files
    DB_DIR = BASE_DIR / "database"
    DB_DIR.mkdir(exist_ok=True)

    # SQLAlchemy DB URI: prefer env var; fallback to local SQLite file
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{DB_DIR / 'bookstore.db'}"
    )
    # Disable legacy signal overhead; not needed
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Sessions: keep a login alive for 8 hours by default
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
