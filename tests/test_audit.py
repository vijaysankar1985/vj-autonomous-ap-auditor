"""External-judge unit and API tests for deterministic AP audit rules."""

import sqlite3
from pathlib import Path

from fastapi.testclient import TestClient

from src.api.main import app
from src.audit.rules import run_audit
from src.ingestion.pipeline import init_sqlite


def _seed_db(db_path: Path, rows: list[tuple]) -> None:
    conn = init_sqlite(db_path)
    conn.executemany(
        """
        INSERT INTO extracted_invoices (
            source_file, pages, doc_type, invoice_id, vendor_name, buyer_name,
            invoice_date, due_date, po_number, currency, subtotal, tax_amount,
            total_amount, language, confidence, audit_flags, line_items_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    conn.commit()
    conn.close()


def test_duplicate_and_short_gap_detection(tmp_path: Path):
    db = tmp_path / "test.db"
    _seed_db(
        db,
        [
            ("a.pdf", "1", "INVOICE", "INV-1", "Acme", "Buyer", "2025-01-01", None, None, "USD", 100.0, 0.0, 100.0, "en", 0.99, "[]", "[]"),
            ("a.pdf", "2", "INVOICE", "INV-1", "Acme", "Buyer", "2025-01-03", None, None, "USD", 100.0, 0.0, 100.0, "en", 0.99, "[]", "[]"),
            ("a.pdf", "3", "CREDIT_MEMO", "CM-1", "Acme", "Buyer", "2025-01-04", None, None, "USD", 20.0, 0.0, 20.0, "en", 0.99, '["IS_CREDIT_MEMO"]', "[]"),
        ],
    )
    results = {r["pages"]: r for r in run_audit(db)}
    assert any("DUPLICATE_INVOICE_ID" in f for f in results["1"]["flags"])
    assert any("DUPLICATE_INVOICE_ID" in f for f in results["2"]["flags"])
    assert any("SHORT_VENDOR_GAP(gap_days=2" in f for f in results["2"]["flags"])
    # Credit memo should NOT trigger a false SHORT_VENDOR_GAP
    assert not any("SHORT_VENDOR_GAP" in f for f in results["3"]["flags"])


def test_currency_safe_outlier_detection(tmp_path: Path):
    db = tmp_path / "test.db"
    _seed_db(
        db,
        [
            ("b.pdf", "1", "INVOICE", "E-1", "EuroCo", "Buyer", "2025-01-01", None, None, "EUR", 100.0, 0.0, 100.0, "fr", 0.99, "[]", "[]"),
            ("b.pdf", "2", "INVOICE", "E-2", "EuroCo", "Buyer", "2025-01-20", None, None, "EUR", 100.0, 0.0, 100.0, "fr", 0.99, "[]", "[]"),
            ("b.pdf", "3", "INVOICE", "E-3", "EuroCo", "Buyer", "2025-02-15", None, None, "EUR", 900.0, 0.0, 900.0, "fr", 0.99, "[]", "[]"),
            # Single GBP invoice for same vendor must not skew EUR average or self-flag
            ("b.pdf", "4", "INVOICE", "G-1", "EuroCo", "Buyer", "2025-03-01", None, None, "GBP", 5000.0, 0.0, 5000.0, "en", 0.99, "[]", "[]"),
        ],
    )
    results = {r["invoice_id"]: r for r in run_audit(db)}
    assert any("AMOUNT_OUTLIER" in f for f in results["E-3"]["flags"])
    assert not any("AMOUNT_OUTLIER" in f for f in results["G-1"]["flags"])


def test_fastapi_flagged_invoices_endpoint():
    client = TestClient(app)
    resp = client.get("/flagged-invoices")
    assert resp.status_code == 200
    body = resp.json()
    assert body["count"] == 8

    single = client.get("/flagged-invoices/764084")
    assert single.status_code == 200
    assert any("SHORT_VENDOR_GAP" in f for f in single.json()["flags"])