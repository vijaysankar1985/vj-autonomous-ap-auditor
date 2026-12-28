"""
Deterministic AP audit rules running directly against extracted_invoices.db.
Replaces legacy hardcoded-path scripts and feeds both FastAPI and the LangGraph agent.
"""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

from src.config import RAW_DIR

DEFAULT_DB = RAW_DIR / "extracted_invoices.db"


def _connect(db_path: Path) -> sqlite3.Connection:
    if not db_path.exists():
        raise FileNotFoundError(
            f"Database not found at '{db_path}'. Run `python -m src.ingestion.pipeline` first."
        )
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def run_audit(
    db_path: Path = DEFAULT_DB,
    gap_days_threshold: int = 7,
    outlier_multiplier: float = 1.5,
) -> list[dict[str, Any]]:
    """
    Run all deterministic AP audit rules and return one structured record per invoice,
    including combined ingestion + SQL audit flags and risk severity.
    """
    conn = _connect(db_path)
    try:
        rows = conn.execute(
            """
            SELECT id, source_file, pages, doc_type, invoice_id, vendor_name,
                   buyer_name, invoice_date, due_date, po_number, currency,
                   subtotal, tax_amount, total_amount, language, confidence, audit_flags
            FROM extracted_invoices
            ORDER BY id
            """
        ).fetchall()

        records: dict[int, dict[str, Any]] = {}
        for r in rows:
            item = dict(r)
            item["flags"] = json.loads(item.pop("audit_flags") or "[]")
            item["vendor_avg"] = None
            records[item["id"]] = item

        # Rule 1: Exact duplicate (invoice_id + doc_type)
        dup_rows = conn.execute(
            """
            SELECT id, invoice_id, doc_type,
                   COUNT(*) OVER (PARTITION BY invoice_id, doc_type) AS dup_count
            FROM extracted_invoices
            WHERE invoice_id IS NOT NULL AND invoice_id != ''
            """
        ).fetchall()
        for r in dup_rows:
            if r["dup_count"] > 1:
                records[r["id"]]["flags"].append(f"DUPLICATE_INVOICE_ID(count={r['dup_count']})")

        # Rule 2: Short gap (< gap_days_threshold) between consecutive invoices per vendor
        gap_rows = conn.execute(
            """
            SELECT id, invoice_id, vendor_name, invoice_date,
                   LAG(invoice_date) OVER (PARTITION BY vendor_name ORDER BY invoice_date, id) AS prev_date,
                   LAG(invoice_id)   OVER (PARTITION BY vendor_name ORDER BY invoice_date, id) AS prev_invoice_id
            FROM extracted_invoices
            WHERE vendor_name IS NOT NULL AND invoice_date IS NOT NULL AND doc_type = 'INVOICE'
            """
        ).fetchall()
        for r in gap_rows:
            if not r["prev_date"]:
                continue
            try:
                curr_dt = datetime.strptime(r["invoice_date"], "%Y-%m-%d")
                prev_dt = datetime.strptime(r["prev_date"], "%Y-%m-%d")
            except ValueError:
                continue
            gap = (curr_dt - prev_dt).days
            if 0 <= gap < gap_days_threshold:
                records[r["id"]]["flags"].append(
                    f"SHORT_VENDOR_GAP(gap_days={gap}, prev_invoice={r['prev_invoice_id']})"
                )

        # Rule 3: Currency-safe vendor amount outlier (requires >= 2 invoices for baseline)
        outlier_rows = conn.execute(
            """
            WITH vendor_stats AS (
                SELECT vendor_name, currency,
                       AVG(total_amount) AS avg_amount,
                       COUNT(*)          AS inv_count
                FROM extracted_invoices
                WHERE vendor_name IS NOT NULL AND total_amount IS NOT NULL AND doc_type = 'INVOICE'
                GROUP BY vendor_name, currency
            )
            SELECT i.id, i.total_amount, ROUND(vs.avg_amount, 2) AS vendor_avg, vs.inv_count
            FROM extracted_invoices i
            JOIN vendor_stats vs
              ON i.vendor_name = vs.vendor_name AND i.currency = vs.currency
            WHERE i.doc_type = 'INVOICE' AND vs.inv_count >= 2
            """
        ).fetchall()
        for r in outlier_rows:
            rec = records[r["id"]]
            rec["vendor_avg"] = r["vendor_avg"]
            if r["vendor_avg"] and r["total_amount"] > r["vendor_avg"] * outlier_multiplier:
                ratio = round(r["total_amount"] / r["vendor_avg"], 2)
                rec["flags"].append(
                    f"AMOUNT_OUTLIER(amount={r['total_amount']}, vendor_avg={r['vendor_avg']}, ratio={ratio}x)"
                )

        # Assign deterministic status
        for rec in records.values():
            rec["status"] = "FLAGGED" if rec["flags"] else "CLEAN"

        return list(records.values())
    finally:
        conn.close()


def get_flagged_invoices(db_path: Path = DEFAULT_DB) -> list[dict[str, Any]]:
    """Return only invoices that triggered one or more audit flags."""
    return [r for r in run_audit(db_path) if r["status"] == "FLAGGED"]


if __name__ == "__main__":
    results = run_audit()
    flagged = [r for r in results if r["status"] == "FLAGGED"]
    print(f"\nAudit complete: {len(results)} total | {len(flagged)} flagged | {len(results) - len(flagged)} clean\n")
    for r in results:
        print(
            f"[{r['status']:<7}] {r['doc_type']:<11} #{str(r['invoice_id']):<8} | "
            f"{str(r['vendor_name']):<20} | {r['currency']} {str(r['total_amount']):>9} | {r['flags']}"
        )