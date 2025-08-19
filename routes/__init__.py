# routes/__init__.py
"""
Blueprint re-exports for cleaner imports.

Usage:
    from routes import auth_bp, dashboard_bp, inventory_bp, sales_bp
"""

# Re-export blueprints for cleaner imports (used by app.py and others)
from .auth import auth_bp
from .dashboard import dashboard_bp
from .inventory import inventory_bp
from .sales_reports import sales_bp

# What this package exposes when imported with "from routes import *"
__all__ = ["auth_bp", "dashboard_bp", "inventory_bp", "sales_bp"]