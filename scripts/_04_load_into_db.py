# scripts/_04_load_into_db.py
"""
Step 04: Load cleaned CSVs into the database.

- Reads:
    data/final data/inventory_for_import.csv
    data/final data/sales_for_import.csv
- Inserts inventory rows, then links sales to inventory by (title, author).
- Decreases inventory quantities when sales are recorded.
- Writes any failed/unknown rows to data/_04_rejects_sales_load.csv
"""

import pandas as pd
from datetime import datetime
from pathlib import Path
import sys

# Allow "scripts/" code to import app/models from project root
sys.path.append(str(Path(__file__).resolve().parents[1]))

from app import app
from models import db
from models.inventory import ManageInventory
from models.sales import TrackSales

def main():
    # Input CSVs produced by earlier ETL steps
    inv_csv   = "data/final data/inventory_for_import.csv"
    sales_csv = "data/final data/sales_for_import.csv"

    # Load CSVs into DataFrames
    inv   = pd.read_csv(inv_csv, encoding="utf-8")
    sales = pd.read_csv(sales_csv, encoding="utf-8")

    # DB operations must run inside the Flask app context
    with app.app_context():
        # ---- Load inventory table ----
        for _, r in inv.iterrows():
            db.session.add(ManageInventory(
                title=str(r["title"]).strip(),
                author=str(r["author"]).strip(),
                genre=(str(r["genre"]).strip() or "Unknown"),
                quantity=int(r["quantity"]),
                price=float(r["price"]),
            ))
        db.session.commit()
        print(f"Inserted inventory rows: {len(inv)}")

        # Build quick lookup maps to connect sales -> inventory IDs
        books = ManageInventory.query.with_entities(
            ManageInventory.id, ManageInventory.title, ManageInventory.author, ManageInventory.genre
        ).all()
        make_key = lambda t, a: (str(t).strip().lower(), str(a).strip().lower())
        id_by_key = { make_key(b.title, b.author): b.id for b in books }
        genre_by_id = { b.id: b.genre for b in books }

        # ---- Load sales + decrement stock ----
        rejects = []
        for _, r in sales.iterrows():
            try:
                # Match CSV sale to an inventory book by (title, author)
                t  = str(r["book_title"]).strip()
                a  = str(r["book_author"]).strip()
                k  = make_key(t, a)
                bid = id_by_key.get(k)
                if not bid:
                    rejects.append(r)
                    continue

                # Parse sale fields and compute total
                qty = int(r["quantity"])
                up  = float(r["unit_price"])
                dt  = datetime.strptime(str(r["date"]), "%Y-%m-%d")
                total = round(qty * up, 2)

                # Ensure we have enough stock before recording sale
                book  = db.session.get(ManageInventory, bid)
                if (book is None) or (book.quantity < qty):
                    rejects.append(r)
                    continue

                # Record sale; also store genre for reporting convenience
                db.session.add(TrackSales(
                    book_id=bid,
                    quantity=qty,
                    total_price=total,
                    date=dt,
                    genre=genre_by_id.get(bid, "Unknown"),
                ))

                # Decrease on-hand quantity
                book.quantity = book.quantity - qty
            except Exception:
                # Anything unexpected is captured and written to rejects CSV
                rejects.append(r)
                continue

        db.session.commit()
        print(f"Inserted sales rows: {len(sales) - len(rejects)}")

        # Save rejects for review/debug (e.g., unmatched titles/authors or low stock)
        if rejects:
            pd.DataFrame(rejects).to_csv("data/_04_rejects_sales_load.csv", index=False, encoding="utf-8")
            print(f"Rejects: {len(rejects)} -> data/_04_rejects_sales_load.csv")

if __name__ == "__main__":
    main()
