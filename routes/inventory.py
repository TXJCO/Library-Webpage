# routes/inventory.py
# Inventory blueprint: page + CRUD endpoints.
# Endpoints:
# - GET  /manage_inventory      -> HTML page
# - GET  /get_books             -> JSON list of books
# - POST /add_book              -> add one book
# - POST /update_book           -> update an existing book
# - POST /delete_book           -> delete by id

import logging
from functools import wraps
from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for, flash
from models import db
from models.inventory import ManageInventory

inventory_bp = Blueprint("inventory", __name__)
logger = logging.getLogger("bookstore.inventory")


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


# GET /manage_inventory — render page (form + table)
@inventory_bp.route("/manage_inventory", methods=["GET"])
@login_required
def manage_inventory_page():
    logger.info("Render manage_inventory page")
    return render_template("manage_inventory.html")


# GET /get_books — return all books as JSON for the table
@inventory_bp.route("/get_books", methods=["GET"])
@login_required
def get_books():
    books = ManageInventory.query.order_by(ManageInventory.id.asc()).all()
    data = [
        {
            "id": b.id,
            "title": b.title,
            "author": b.author,
            "quantity": b.quantity,
            "price": b.price,
            "genre": b.genre,
        }
        for b in books
    ]
    logger.info("get_books count=%d", len(data))
    return jsonify({"books": data}), 200


# POST /add_book — create a new book (accepts JSON or form data)
@inventory_bp.route("/add_book", methods=["POST"])
@login_required
def add_book():
    payload = request.get_json(silent=True) or request.form
    title = (payload.get("title") or "").strip()
    author = (payload.get("author") or "").strip()
    quantity = payload.get("quantity")
    price = payload.get("price")
    genre = (payload.get("genre") or "Unknown").strip() or "Unknown"

    # Required fields
    if not title or not author:
        logger.warning("add_book validation failed title=%r author=%r", title, author)
        return jsonify({"error": "Title and author are required."}), 400

    # Numeric type checks
    try:
        quantity = int(quantity)
        price = float(price)
    except (TypeError, ValueError):
        logger.warning("add_book bad types quantity=%r price=%r", quantity, price)
        return jsonify({"error": "Quantity must be int and price must be number."}), 400

    # Insert and commit
    book = ManageInventory(title=title, author=author, quantity=quantity, price=price, genre=genre)
    db.session.add(book)
    db.session.commit()
    logger.info("add_book success id=%d title=%r author=%r", book.id, book.title, book.author)
    return jsonify({"message": "Book added.", "id": book.id}), 201


# POST /update_book — partial update by id
@inventory_bp.route("/update_book", methods=["POST"])
@login_required
def update_book():
    payload = request.get_json(silent=True) or request.form
    book_id = payload.get("id")
    if not book_id:
        logger.warning("update_book missing id")
        return jsonify({"error": "Missing id."}), 400

    # Validate ID
    try:
        book_id = int(book_id)
    except ValueError:
        logger.warning("update_book invalid id=%r", book_id)
        return jsonify({"error": "Invalid id."}), 400

    # Lookup
    book = db.session.get(ManageInventory, book_id)
    if not book:
        logger.warning("update_book not found id=%r", book_id)
        return jsonify({"error": "Book not found."}), 404

    # Apply changes if present
    if "title" in payload:
        book.title = (payload.get("title") or book.title).strip()
    if "author" in payload:
        book.author = (payload.get("author") or book.author).strip()
    if "quantity" in payload:
        try:
            book.quantity = int(payload.get("quantity"))
        except (TypeError, ValueError):
            return jsonify({"error": "Quantity must be int."}), 400
    if "price" in payload:
        try:
            book.price = float(payload.get("price"))
        except (TypeError, ValueError):
            return jsonify({"error": "Price must be number."}), 400
    if "genre" in payload:
        book.genre = (payload.get("genre") or "Unknown").strip() or "Unknown"

    db.session.commit()
    logger.info("update_book success id=%d", book.id)
    return jsonify({"message": "Book updated."}), 200


# POST /delete_book — hard delete by id
@inventory_bp.route("/delete_book", methods=["POST"])
@login_required
def delete_book():
    payload = request.get_json(silent=True) or request.form
    book_id = payload.get("id")
    if not book_id:
        logger.warning("delete_book missing id")
        return jsonify({"error": "Missing id."}), 400

    # Validate ID
    try:
        book_id = int(book_id)
    except ValueError:
        logger.warning("delete_book invalid id=%r", book_id)
        return jsonify({"error": "Invalid id."}), 400

    # Lookup and delete
    book = db.session.get(ManageInventory, book_id)
    if not book:
        logger.warning("delete_book not found id=%r", book_id)
        return jsonify({"error": "Book not found."}), 404

    db.session.delete(book)
    db.session.commit()
    logger.info("delete_book success id=%d", book_id)
    return jsonify({"message": "Book deleted."}), 200
