# models/sales.py
# Sales model for tracking book sales.

from datetime import datetime
from models import db

# SQLAlchemy model: one row per sale event
class TrackSales(db.Model):
    id = db.Column(db.Integer, primary_key=True)                         # primary key
    book_id = db.Column(db.Integer, db.ForeignKey('manage_inventory.id'), nullable=False)  # linked book
    quantity = db.Column(db.Integer, nullable=False)                     # units sold
    total_price = db.Column(db.Float, nullable=False)                    # qty * unit price at time of sale
    date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)  # when the sale occurred (UTC)
    genre = db.Column(db.String(100), nullable=False, default="Unknown") # cached for reporting
