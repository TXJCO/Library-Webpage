# models/inventory.py
# Inventory model for books.

from models import db

# SQLAlchemy model: one row per book in inventory
class ManageInventory(db.Model):
    id = db.Column(db.Integer, primary_key=True)            # primary key
    title = db.Column(db.String(150), nullable=False)       # book title
    author = db.Column(db.String(150), nullable=False)      # author name
    quantity = db.Column(db.Integer, nullable=False)        # on-hand stock
    price = db.Column(db.Float, nullable=False)             # unit price
    genre = db.Column(db.String(100), nullable=False, default="Unknown")  # category for reports