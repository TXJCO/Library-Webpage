# routes/dashboard.py
# Dashboard blueprint.
# Simple login-required page that reads username/role from session.
# Also defines a lightweight @login_required decorator used to gate routes.

import logging
from functools import wraps
from flask import Blueprint, render_template, session, redirect, url_for, flash, request

# Namespace for dashboard-related routes
dashboard_bp = Blueprint("dashboard", __name__)
logger = logging.getLogger("bookstore.dashboard")


# Decorator to protect routes:
# - If no user_id is in session (set on successful login), redirect to login.
# - Otherwise, continue to the original view.
def login_required(view_func):
    @wraps(view_func)  # preserve fn name/docstring for debugging + logs
    def wrapper(*args, **kwargs):
        # Gate: block anonymous access (session is created by auth.login)
        if not session.get("user_id"):
            logger.warning("Blocked unauthenticated access to %s", request.path)
            flash("Please log in.")
            return redirect(url_for("auth.login_page"))
        return view_func(*args, **kwargs)
    return wrapper


# GET /dashboard — render the dashboard with current user's username and role
@dashboard_bp.route("/dashboard", methods=["GET"])
@login_required
def dashboard():
    username = session.get("username")
    role = session.get("role")
    logger.info("Render dashboard user=%s role=%s", username, role)
    # Template uses 'role' for the greeting text
    return render_template("dashboard.html", username=username, role=role)
