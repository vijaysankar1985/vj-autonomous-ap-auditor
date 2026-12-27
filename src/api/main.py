"""
api/main.py
FastAPI service — serves flagged invoices as JSON.
Run with: uvicorn api.main:app --reload
"""

import csv
import os
from fastapi import FastAPI, HTTPException

app = FastAPI(
    title="Autonomous AP Invoice Auditor",
    description="Serves flagged invoices for human review",
    version="0.1.0"
)

FLAGGED_CSV_PATH = os.path.join("data", "processed", "flagged_invoices.csv")


def load_flagged_invoices() -> list[dict]:
    """Read flagged_invoices.csv and return as list of dicts."""
    if not os.path.exists(FLAGGED_CSV_PATH):
        raise FileNotFoundError(f"CSV not found at {FLAGGED_CSV_PATH}")
    
    invoices = []
    with open(FLAGGED_CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            invoices.append({
                "invoice_id":   row["invoice_id"],
                "vendor_name":  row["vendor_name"],
                "amount":       float(row["amount"]),
                "invoice_date": row["invoice_date"],
                "status":       row["status"],
                "vendor_avg":   float(row["vendor_avg"]),
                "flag_reason":  row.get("flag_reason", "amount > vendor average")
            })
    return invoices


@app.get("/")
def root():
    return {"service": "AP Invoice Auditor", "status": "running"}


@app.get("/flagged-invoices")
def get_flagged_invoices():
    """
    Returns all flagged invoices from the last audit run.
    These are invoices where amount exceeds vendor average.
    """
    try:
        invoices = load_flagged_invoices()
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    
    return {
        "count": len(invoices),
        "flagged_invoices": invoices
    }


@app.get("/flagged-invoices/{invoice_id}")
def get_single_invoice(invoice_id: str):
    """Returns a single flagged invoice by ID."""
    try:
        invoices = load_flagged_invoices()
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    
    match = [inv for inv in invoices if inv["invoice_id"] == invoice_id]
    if not match:
        raise HTTPException(
            status_code=404,
            detail=f"{invoice_id} not found in flagged invoices"
        )
    return match[0]