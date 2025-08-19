# models/users.py
# User model for authentication/roles.

from models import db

# SQLAlchemy model: one row per user
class Users1(db.Model):
    id = db.Column(db.Integer, primary_key=True)                 # primary key
    username = db.Column(db.String(150), nullable=False, unique=True)  # login name (unique)
    password = db.Column(db.String(150), nullable=False)         # hashed password
    role = db.Column(db.String(50), nullable=False)              # e.g., "admin" or "employee"