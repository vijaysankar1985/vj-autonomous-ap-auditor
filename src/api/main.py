"""
FastAPI service — serves live deterministic AP audit results from extracted_invoices.db.
Run with: uvicorn src.api.main:app --reload
"""

from fastapi import FastAPI, HTTPException, Query

from src.audit.rules import get_flagged_invoices, run_audit

app = FastAPI(
    title="Autonomous AP Invoice Auditor",
    description="Serves deterministic AP audit results for human review and agent tooling",
    version="0.2.0",
)


@app.get("/")
def root():
    return {"service": "AP Invoice Auditor", "status": "running", "version": "0.2.0"}


@app.get("/invoices")
def list_invoices(status: str | None = Query(default=None, pattern="^(FLAGGED|CLEAN)$")):
    """Return all audited invoices, optionally filtered by status (FLAGGED or CLEAN)."""
    try:
        rows = run_audit()
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

    if status:
        rows = [r for r in rows if r["status"] == status]
    return {"count": len(rows), "invoices": rows}


@app.get("/flagged-invoices")
def list_flagged_invoices():
    """Return all flagged invoices from extracted_invoices.db."""
    try:
        invoices = get_flagged_invoices()
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {"count": len(invoices), "flagged_invoices": invoices}


@app.get("/flagged-invoices/{invoice_id}")
def get_single_flagged_invoice(invoice_id: str):
    """Return a single flagged invoice by invoice_id."""
    try:
        invoices = get_flagged_invoices()
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

    match = [inv for inv in invoices if inv["invoice_id"] == invoice_id]
    if not match:
        raise HTTPException(status_code=404, detail=f"{invoice_id} not found in flagged invoices")
    return match[0]