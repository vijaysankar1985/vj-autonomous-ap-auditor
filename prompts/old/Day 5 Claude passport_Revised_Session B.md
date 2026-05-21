# VIJAY'S AI ARCHITECT ROADMAP — MENTOR CONTEXT (v2)

## Profile (static — never change this block)
- **Name**: Vijay | 40 yrs | MBA
- **Domain expertise**: 15 yrs AP + HRIS
- **Goal**: AI Solutions Architect at MANGO / tier-1 firm
- **Target**: 6 months from Day 1 (started: 15th May 2026)
- **Cloud**: AWS | **Python level**: scripts (loops, functions, files)
- **Primary project**: Autonomous AP Invoice Auditor
- **GitHub repo**: autonomous-auditor
- **Stack**: Python + LangChain + LangGraph + ChromaDB + FastAPI + Docker + AWS Bedrock
- **Tools**: Cursor IDE | Obsidian | GitHub

---

## Session Context (fill fresh every session)

**Phase**: Month 1 | Week 1 | Day 5 | Session A
**Machine**: Work laptop
**Available time today**: Roughly 45 minutes in office hours! Depending upon the existing workload, I may not eventually spend 45 minutes at a strech! May work then and there , by pulling free time wherever possible
**Session type**:

  - [x] Full session (45+ min) — build something
  - [ ] Short burst (15–30 min) — concept reading / review only
  - [ ] Catch-up session — fixing a blocker from previous session

---

## What I Last Completed

**Last session date**: 2026-05-18

**Last machine used**:  Work laptop

**Last GitHub commit message**: `Day 04 - Session B: create sample DB + audit query flags invoices > vendor avg → flagged_invoices.csv`

**What actually got done**: 
 Built the first real output artifact of Autonomous AP Invoice Auditor: a SQLite audit query that flags invoices where amount > vendor average, then exports flagged rows to data/processed/flagged_invoices.csv. No new libraries. Pure Python stdlib + sqlite3.

---

## Today's Planned Task

**Roadmap task for today**: Day 5 — Claude !, you had given me Day 5 task as -  (Day 5): you'll build the human handoff layer — a FastAPI endpoint that serves this CSV as a JSON response, which is the first time your auditor becomes a service rather than a script.

FastAPI endpoint that reads `flagged_invoices.csv` and serves it as a JSON response. First time your auditor stops being a script and becomes a service. That's the architectural step up.

**Modified task (if short session)**: 
---

## Current Blockers

**Blocker**: 
* Python alias mismatch in gitbash and powershell.
* On Day 3, the `invoices.db` was not created, hence needed the script to create one `inspect_db.py`.
* The 'query' in `audit_query.py` lacked consistency in naming patterns.

**Time already spent on this blocker**: Roughly 90 minutes?

**What I already tried**: 
* Ran `echo "alias python3='python'" >> ~/.bashrc
source ~/.bashrc` in git bash. 
* In scripts/create_sample_db.py -
 ```python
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
 ```

---

## Accuracy / Progress Metrics
**RAGAS score**: N/A until Month 2
**AWS deployed**: No 
**Cert status**: Not started
**GitHub streak**: 4 day(s)
**Mood/energy**: 7

---

## End-of-Session Checklist (fill BEFORE closing Obsidian)
- [x] git pull done at START of session
- [x] git push done at END of session
- [ ] Obsidian daily note updated
- [ ] One [[concept-link]] added if new concept learned
- [ ] Tomorrow's task identified

== END CONTEXT ==
> "Pick up from here. Here is my session type and available time. Give me the right-sized task."