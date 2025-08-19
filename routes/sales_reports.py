# routes/sales_reports.py
# Sales Reports blueprint.
# Endpoints:
# - GET  /track_sales           -> HTML page for charts
# - GET  /get_sales_history     -> JSON list of sales with book titles
# - POST /generate_sales_report -> JSON daily totals (units + revenue) with optional date range

import logging
from functools import wraps
from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for, flash
from sqlalchemy import func

from models import db
from models.sales import TrackSales
from models.inventory import ManageInventory

sales_bp = Blueprint("sales", __name__)
logger = logging.getLogger("bookstore.sales")


# Simple guard: require a logged-in user (session['user_id'])
def login_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            logger.warning("Blocked unauthenticated access to %s", request.path)
            flash("Please log in.")
            return redirect(url_for("auth.login_page"))
        return view_func(*args, **kwargs)
    return wrapper


# GET /track_sales — render the sales charts page
@sales_bp.route("/track_sales", methods=["GET"])
@login_required
def sales_page():
    logger.info("Render sales_report page")
    # Change template name here if your file is different
    return render_template("sales_report.html")


# GET /get_sales_history — return recent sales with book titles (JSON)
@sales_bp.route("/get_sales_history", methods=["GET"])
@login_required
def get_sales_history():
    rows = (
        db.session.query(
            TrackSales.id,
            TrackSales.book_id,
            ManageInventory.title,
            TrackSales.quantity,
            TrackSales.total_price,
            TrackSales.date,
        )
        .join(ManageInventory, ManageInventory.id == TrackSales.book_id)
        .order_by(TrackSales.date.desc())
        .all()
    )

    data = []
    for r in rows:
        data.append(
            {
                "id": r.id,
                "book_id": r.book_id,
                "title": r.title,
                "quantity": r.quantity,
                "total_price": float(r.total_price),
                "date": r.date.isoformat(),
            }
        )
    logger.info("get_sales_history count=%d", len(data))
    return jsonify({"sales": data}), 200


# POST /generate_sales_report — daily totals (units + revenue), optional date range
@sales_bp.route("/generate_sales_report", methods=["POST"])
@login_required
def generate_sales_report():
    payload = request.get_json(silent=True) or request.form
    start = payload.get("start_date")
    end = payload.get("end_date")

    # Parse YYYY-MM-DD; both optional
    try:
        start_date = datetime.strptime(start, "%Y-%m-%d").date() if start else None
    except Exception:
        logger.warning("generate_sales_report invalid start_date=%r", start)
        return jsonify({"error": "Invalid start_date format. Use YYYY-MM-DD."}), 400

    try:
        end_date = datetime.strptime(end, "%Y-%m-%d").date() if end else None
    except Exception:
        logger.warning("generate_sales_report invalid end_date=%r", end)
        return jsonify({"error": "Invalid end_date format. Use YYYY-MM-DD."}), 400

    # Validate range (inclusive semantics preserved below)
    if start_date and end_date and start_date > end_date:
        logger.warning(
            "generate_sales_report start_date_after_end_date start=%s end=%s",
            start, end
        )
        return jsonify({"error": "start_date cannot be after end_date."}), 400

    q = db.session.query(
        func.date(TrackSales.date).label("d"),
        func.sum(TrackSales.total_price).label("revenue"),
        func.sum(TrackSales.quantity).label("units"),
    )

    if start_date:
        q = q.filter(TrackSales.date >= start_date)
    if end_date:
        # inclusive end date
        q = q.filter(TrackSales.date < (end_date + timedelta(days=1)))

    q = q.group_by(func.date(TrackSales.date)).order_by(func.date(TrackSales.date).asc())
    rows = q.all()

    daily = [
        {"date": str(d), "revenue": float(revenue or 0.0), "units": int(units or 0)}
        for d, revenue, units in rows
    ]
    logger.info(
        "generate_sales_report rows=%d start=%s end=%s",
        len(daily),
        start if start else "None",
        end if end else "None",
    )
    return jsonify({"daily_totals": daily}), 200


# POST /record_sale — create a sale and decrement inventory
@sales_bp.route("/record_sale", methods=["POST"])
@login_required
def record_sale():
    payload = request.get_json(silent=True) or request.form
    book_id = payload.get("book_id")
    qty = payload.get("quantity")

    # Validate types
    try:
        book_id = int(book_id)
        qty = int(qty)
    except (TypeError, ValueError):
        logger.warning(
            "record_sale invalid types book_id=%r qty=%r user=%s",
            book_id, qty, session.get("username")
        )
        return jsonify({"error": "book_id and quantity must be integers."}), 400

    if qty <= 0:
        return jsonify({"error": "Quantity must be > 0."}), 400

    # Look up book
    book = db.session.get(ManageInventory, book_id)
    if not book:
        return jsonify({"error": "Book not found."}), 404
    if book.quantity < qty:
        return jsonify({"error": "Not enough stock."}), 400

    # Create sale and update stock
    total = round(qty * float(book.price), 2)
    sale = TrackSales(
        book_id=book.id,
        quantity=qty,
        total_price=total,
        date=datetime.utcnow(),
        genre=book.genre 
    )
    book.quantity -= qty

    db.session.add(sale)
    db.session.commit()

    logger.info(
        "record_sale sale_id=%s book_id=%s qty=%s total=%.2f remaining=%s user=%s",
        sale.id, book.id, qty, total, book.quantity, session.get("username")
    )
    return jsonify({"message": "Sale recorded.", "sale_id": sale.id, "remaining": book.quantity}), 201


# POST /generate_genre_report — totals by genre (revenue + units), optional date range
@sales_bp.route("/generate_genre_report", methods=["POST"])
@login_required
def generate_genre_report():
    payload = request.get_json(silent=True) or {}
    start = payload.get("start_date")
    end   = payload.get("end_date")

    q = db.session.query(
        TrackSales.genre.label("genre"),
        func.sum(TrackSales.total_price).label("revenue"),
        func.sum(TrackSales.quantity).label("units"),
    )

    if start:
        s = datetime.fromisoformat(start)
        q = q.filter(TrackSales.date >= s)
    if end:
        e = datetime.fromisoformat(end) + timedelta(days=1)  # inclusive
        q = q.filter(TrackSales.date < e)

    rows = q.group_by(TrackSales.genre).all()

    genres = [
        {"genre": g or "Unknown", "revenue": round(float(rev or 0), 2), "units": int(units or 0)}
        for g, rev, units in rows
    ]
    genres.sort(key=lambda x: x["revenue"], reverse=True)
    return jsonify({"genres": genres}), 200