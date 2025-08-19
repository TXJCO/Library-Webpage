# routes/auth.py
"""
Auth blueprint: login + logout only.
- /        -> login page
- /login   -> POST login
- /logout  -> clears session and redirects to login
"""

import logging
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash
from models import db
from models.users import Users1

auth_bp = Blueprint("auth", __name__)
logger = logging.getLogger("bookstore.auth")  # child logger of "bookstore"


@auth_bp.route("/", methods=["GET"])
def login_page():
    """Render the login page template."""
    logger.info("Render login page")
    return render_template("login.html")


@auth_bp.route("/login", methods=["POST"])
def login():
    """
    Handle login form submission:
    - read username/password
    - validate presence
    - look up user and verify hashed password
    - on success: store user info in session and go to dashboard
    """
    # Pull credentials from form
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    logger.info("Login attempt user=%s", username)

    # Basic required fields check
    if not username or not password:
        logger.warning("Login missing fields user=%s", username)
        flash("Username and password are required.")
        return redirect(url_for("auth.login_page"))

    # Find user record
    user = Users1.query.filter_by(username=username).first()
    if not user:
        logger.warning("Login failed (no user) user=%s", username)
        flash("Invalid credentials.")
        return redirect(url_for("auth.login_page"))

    # Verify password (hash check). If hash is bad/unknown, treat as invalid.
    try:
        valid = check_password_hash(user.password, password)
    except Exception:
        valid = False

    if not valid:
        logger.warning("Login failed (bad password) user=%s", username)
        flash("Invalid credentials.")
        return redirect(url_for("auth.login_page"))

    # Persist minimal identity/role in the session
    session["user_id"] = user.id
    session["username"] = user.username
    session["role"] = user.role

    logger.info("Login success user=%s", username)
    return redirect(url_for("dashboard.dashboard"))


@auth_bp.route("/logout", methods=["GET"])
def logout():
    """Clear the session and return to the login page."""
    username = session.get("username")
    session.clear()
    logger.info("Logout user=%s", username or "anonymous")
    return redirect(url_for("auth.login_page"))