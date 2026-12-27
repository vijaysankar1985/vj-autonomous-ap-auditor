"""
create_sample_db.py
Creates invoices.db with realistic AP invoice data for auditor development.
Run once. Safe to re-run — drops and recreates the table.
"""

import sqlite3
import os

DB_PATH = "data/raw/invoices.db"

os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

conn = sqlite3.connect(DB_PATH)
conn.execute("DROP TABLE IF EXISTS invoices")

conn.execute("""
    CREATE TABLE invoices (
        invoice_id    TEXT PRIMARY KEY,
        vendor_name   TEXT NOT NULL,
        amount        REAL NOT NULL,
        invoice_date  TEXT NOT NULL,
        status        TEXT NOT NULL
    )
""")

invoices = [
    # Infosys — avg ~9333, one outlier at 28000
    ("INV-001", "Infosys Ltd",         8500.00,  "2026-01-10", "paid"),
    ("INV-002", "Infosys Ltd",         9200.00,  "2026-01-25", "paid"),
    ("INV-003", "Infosys Ltd",        10300.00,  "2026-02-10", "paid"),
    ("INV-004", "Infosys Ltd",         9100.00,  "2026-02-28", "paid"),
    ("INV-005", "Infosys Ltd",        28000.00,  "2026-03-15", "pending"),  # FLAGGED

    # Wipro — avg ~5060, one outlier at 12000
    ("INV-006", "Wipro Technologies",  4800.00,  "2026-01-12", "paid"),
    ("INV-007", "Wipro Technologies",  5100.00,  "2026-01-30", "paid"),
    ("INV-008", "Wipro Technologies",  4900.00,  "2026-02-14", "paid"),
    ("INV-009", "Wipro Technologies",  5200.00,  "2026-02-28", "paid"),
    ("INV-010", "Wipro Technologies",  5400.00,  "2026-03-10", "paid"),
    ("INV-011", "Wipro Technologies", 12000.00,  "2026-03-20", "pending"),  # FLAGGED

    # TCS — avg ~7200, two outliers
    ("INV-012", "Tata Consultancy",    7000.00,  "2026-01-08", "paid"),
    ("INV-013", "Tata Consultancy",    7100.00,  "2026-01-22", "paid"),
    ("INV-014", "Tata Consultancy",    7300.00,  "2026-02-05", "paid"),
    ("INV-015", "Tata Consultancy",    7200.00,  "2026-02-19", "paid"),
    ("INV-016", "Tata Consultancy",   18500.00,  "2026-03-05", "pending"),  # FLAGGED
    ("INV-017", "Tata Consultancy",   15000.00,  "2026-03-18", "pending"),  # FLAGGED

    # Office Depot — small vendor, avg ~320
    ("INV-018", "Office Depot",         290.00,  "2026-01-15", "paid"),
    ("INV-019", "Office Depot",         310.00,  "2026-02-01", "paid"),
    ("INV-020", "Office Depot",         340.00,  "2026-02-20", "paid"),
    ("INV-021", "Office Depot",         850.00,  "2026-03-10", "pending"),  # FLAGGED

    # DHL Logistics — avg ~1850
    ("INV-022", "DHL Logistics",       1700.00,  "2026-01-18", "paid"),
    ("INV-023", "DHL Logistics",       1800.00,  "2026-02-02", "paid"),
    ("INV-024", "DHL Logistics",       1950.00,  "2026-02-16", "paid"),
    ("INV-025", "DHL Logistics",       1900.00,  "2026-03-01", "paid"),
    ("INV-026", "DHL Logistics",       4500.00,  "2026-03-22", "pending"),  # FLAGGED
]

conn.executemany(
    "INSERT INTO invoices VALUES (?, ?, ?, ?, ?)",
    invoices
)
conn.commit()

# Verify
count = conn.execute("SELECT COUNT(*) FROM invoices").fetchone()[0]
vendors = conn.execute("SELECT COUNT(DISTINCT vendor_name) FROM invoices").fetchone()[0]
print(f"[DONE] Database created: {count} invoices across {vendors} vendors")
print(f"[PATH] {os.path.abspath(DB_PATH)}")

conn.close()