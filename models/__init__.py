# models/__init__.py
# Shared SQLAlchemy database instance.
# Import `db` from this module in:
# - app.py (to call db.init_app(app))
# - any model modules (e.g., models/users.py)

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()