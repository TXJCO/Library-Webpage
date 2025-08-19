# Bookstore / Library Management (Flask)

A small Flask app to manage books, record sales, and view simple charts. Good for learning Flask, SQLAlchemy, and basic CRUD + reporting. **Not intended for production.**

## Features
- Login/logout (session-based)
- Roles: **admin** (full CRUD)
- Inventory: add, edit, delete books
- Sell books: decrements stock and records a sale
- Reports: daily revenue/units over time + revenue by genre
- SQLite DB (created automatically) + simple seeding
- Rotating logs in `logs/`

## Requirements
- Tested on Python 3.11.x (Windows)
- `pip install -r requirements.txt`

## Environment
Create a `.env` file at the project root:
```
SECRET_KEY=your_long_random_string
ADMIN_USERNAME=your_admin
ADMIN_PASSWORD=your_password
ADMIN_ROLE=admin
LOG_LEVEL=INFO
```

## Setup (Required Steps)

1) **Create & activate a virtual environment, then install dependencies**  
**Windows (PowerShell)**
```powershell
python -m venv venv
venv\Scripts\Activate
pip install -r requirements.txt
```
**macOS/Linux**
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2) **Initialize the database and seed admin**
```bash
python create_db.py --create --seed-admin
```

3) **Load synthetic demo data (REQUIRED for charts & reports)**  
This script loads synthetic sales and inventory rows so the app has realistic data to display.
```bash
python scripts/_04_load_into_db.py
```
It expects these CSVs (included in the repo):
```
data/final data/inventory_for_import.csv
data/final data/sales_for_import.csv
```

4) **Run the app**
```bash
python app.py
```
Open `http://127.0.0.1:5000/` and log in using the admin credentials from your `.env`.

## Notes
- No public signup/registration route.
- The database setup seeds **one admin** during `python create_db.py --create`.
- To add users later, create them manually (one-off script or a DB tool) and set their role (`admin` or `user`) explicitly.

## Development Approach & Attribution
This project was created using an AI pair‑programming workflow.

- **Ownership**: The concept, architecture, data model, routes, and UI/UX are mine.
- **AI Assistance**: I provided the requirements and structure; AI generated code from my specs.
- **Integration & QA**: I integrated modules, tested each step, and troubleshot until the pieces worked together.
- **Intent**: Educational mock environment to demonstrate design, validation, and delivery while using AI as a coding assistant — not production‑hardened.

I disclose this for transparency.

---

## Screenshot Gallery (`system-photos/`)
All screenshots live in `system-photos/` at the repo root. Filenames and captions below for quick reference.

### 01. Script Output
![Script output](system-photos/01-script-output.png)

*Script 01 — Inspect raw CSVs. Reads `data/inventory_master.csv` and `data/sales_history.csv`, prints **head & tail (first/last 5 rows)**, shapes, and column names. Saves Excel checkpoints: `data/_01_raw_inventory_data.xlsx` and `data/_01_raw_sales_data.xlsx` so you can eyeball the data before any transforms.*

### 02. Script Output
![Script output](system-photos/02-script-output.png)

*Script 02 — Clean CSVs. Trims text, parses numbers/dates, drops exact duplicates, and applies basic validity checks. Writes clean files and rejects: `data/_02_clean_inventory.csv`, `data/_02_rejects_inventory.csv`, `data/_02_clean_sales.csv`, `data/_02_rejects_sales.csv`.*

### 03. Script Output
![Script output](system-photos/03-script-output.png)

*Script 3 — Transform for import. Standardizes columns, order, and types; fills safe defaults (e.g., missing genre). Writes step files `data/_03_inventory_for_import.csv`, `data/_03_sales_for_import.csv` and final import files in `data/final data/` (`inventory_for_import.csv`, `sales_for_import.csv`).*

### 04. Scripts Output
![Scripts output](system-photos/04-scripts-output.png)

*Script 4 — Load into DB. Reads the **final import** CSVs, inserts inventory and sales via SQLAlchemy, updates stock counts, and logs any unmatched/invalid rows to `data/_04_rejects_sales_load.csv`. Console output shows inserted counts and confirmations.*

### 05. DB Tables
![DB tables](system-photos/05-db-tables.png)
*Verifies the database schema*


### 06. Login
![Login](system-photos/06-login.png)
*Login page*


### 07. Login Table
![Login table](system-photos/07-login-table.png)
*Shows the users1 table with seeded admin role*


### 08. Dashboard
![Dashboard](system-photos/08-dashboard.png)
*Dashboard view after login*


### 09. Manage Inventory (page)
![Manage inventory page](system-photos/09-manage-inventory.png)
*Inventory management UI listing all books in stock*


### 10. Manage Inventory (table)
![Manage inventory table](system-photos/10-manage-inventory-table.png)
*manage_inventory table reflecting current book stock*


### 11. Track Sales (charts)
![Track sales charts](system-photos/11-track-sales.png)
*Sales charts (no date filter — full 5 years)*


### 12. Track Sales (table)
![Track sales table](system-photos/12-track-sales-table.png)
*track_sales table with loaded data*


### 13. Selected Date Range
![Selected date range](system-photos/13-selected-date-range.png)
*Charts filtered to 1/1/2025–8/18/2025*


### 14. Update Book Quantity
![Update book qty](system-photos/14-update-book-qty.png)
*Updated first book entry quantity to 20,000, genre "Cooking"*


### 15. Quantity Updated (table)
![Qty update table](system-photos/15-qty-update-table.png)
*manage_inventory table showing the updated quantity*


### 16. Make a Sale
![Make sale](system-photos/16-make-sell.png)
*Recorded sale of 15,000 units of the first book entry on 8/18/2025*


### 17. Updated Sales Report
![Updated sales report](system-photos/17-updated-sales-report.png)
*Sales report reflecting changes, charts filtered again to 1/1/2025–8/18/2025; Cooking now leads*
