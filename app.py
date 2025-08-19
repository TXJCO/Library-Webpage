# app.py
"""
App entrypoint for the Bookstore/Library app.

Creates the Flask app, loads config, initializes the database and logging,
adds simple request/response auditing, and registers feature blueprints.
"""

from flask import Flask, request, session
from config import Config
from models import db
from routes import auth_bp, dashboard_bp, inventory_bp, sales_bp
from logging_config import setup_logging


# Create the Flask app; "templates" holds Jinja HTML files
app = Flask(__name__, template_folder="templates")
# Load settings (SECRET_KEY, SQLALCHEMY_DATABASE_URI, etc.)
app.config.from_object(Config)

# Initialize database (bind SQLAlchemy to this app instance)
db.init_app(app)

# Centralized logging
logger = setup_logging("bookstore")
logger.info("DB URI in use: %s", app.config["SQLALCHEMY_DATABASE_URI"])

# Simple request auditing
@app.before_request
def _log_request():
    """Log each incoming request (method/path) and who made it."""
    # Username is stored in session by auth routes; fall back to "anonymous"
    user = session.get("username") or "anonymous"
    logger.info("REQ %s %s user=%s", request.method, request.path, user)

@app.after_request
def _log_response(response):
    """Log the response status after each request."""
    user = session.get("username") or "anonymous"
    logger.info(
        "RES %s %s status=%s user=%s",
        request.method,
        request.path,
        response.status_code,
        user,
    )
    return response

# Register blueprints (exposed via routes/__init__.py)
# - auth_bp: login/logout, session handling
# - dashboard_bp: home/overview pages
# - inventory_bp: books CRUD and listings
# - sales_bp: sales/transactions views
app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(inventory_bp)
app.register_blueprint(sales_bp)

if __name__ == "__main__":
    # Dev convenience: create tables if they don't exist
    with app.app_context():
        db.create_all()
    # Run the dev server; keep debug=True out of production
    app.run(debug=True)
