"""
External-judge tests for Track B -> Track A ingestion pipeline.
Runs 100% offline (zero Gemini API calls).
"""

import sqlite3
import chromadb
from chromadb.config import Settings

from src.config import CHROMA_DIR, RAW_DIR, SAMPLE_INVOICES_DIR
from src.ingestion.pipeline import COLLECTION_NAME, check_arithmetic
from src.ingestion.schemas import ExtractedDocument, LineItem
from src.ingestion.splitter import split_pdf_to_documents


def test_splitter_merges_explicit_multipage_invoices():
    docs = split_pdf_to_documents(SAMPLE_INVOICES_DIR / "BATCH_OF_MIXED_INVOICES.pdf")
    page_groups = [d.pages for d in docs]
    assert len(docs) == 12
    assert [9, 10] in page_groups
    assert [11, 12] in page_groups


def test_check_arithmetic_catches_line_and_total_mismatches():
    bad_doc = ExtractedDocument(
        doc_type="INVOICE",
        invoice_id="TEST-999",
        vendor_name="Acme Corp",
        currency="USD",
        subtotal=200.0,
        tax_amount=20.0,
        total_amount=250.0,  # should be 220.0
        language="en",
        line_items=[LineItem(description="Widget", quantity=1, unit_price=100.0, line_total=100.0)],
        confidence=0.95,
    )
    flags = check_arithmetic(bad_doc)
    assert any("LINE_SUM_MISMATCH" in f for f in flags)
    assert any("TOTAL_MISMATCH" in f for f in flags)


def test_sqlite_and_chromadb_native_where_filtering():
    db_path = RAW_DIR / "extracted_invoices.db"
    assert db_path.exists(), "Run `python -m src.ingestion.pipeline` first."

    conn = sqlite3.connect(str(db_path))
    total_rows = conn.execute("SELECT COUNT(*) FROM extracted_invoices").fetchone()[0]
    credit_memos = conn.execute(
        "SELECT COUNT(*) FROM extracted_invoices WHERE doc_type = 'CREDIT_MEMO'"
    ).fetchone()[0]
    

    # assert total_rows == 12
    assert total_rows == 11
    merged_row = conn.execute(
        "SELECT pages, total_amount, audit_flags FROM extracted_invoices WHERE invoice_id = '772966'"
    ).fetchone()
    assert merged_row == ("6,7", 428.53, "[]")
    assert credit_memos == 2
    conn.close()

    client = chromadb.PersistentClient(
        path=str(CHROMA_DIR),
        settings=Settings(anonymized_telemetry=False),
    )
    col = client.get_collection(COLLECTION_NAME)
    # assert col.count() == 12
    assert col.count() == 11

    # Native `where` filter on real metadata (zero Python-side workaround)
    credits = col.get(where={"doc_type": "CREDIT_MEMO"})
    assert len(credits["ids"]) == 2

    eur_docs = col.get(where={"currency": "EUR"})
    assert len(eur_docs["ids"]) >= 4

def test_is_implicit_continuation_preserves_complete_duplicates():
    from src.ingestion.pipeline import is_implicit_continuation
    from src.ingestion.schemas import ExtractedDocument

    p6_incomplete = ExtractedDocument(
        doc_type="INVOICE", invoice_id="772966", vendor_name="Durial Bureautique",
        currency="EUR", total_amount=None, language="fr", confidence=0.95,
    )
    p7_complete = ExtractedDocument(
        doc_type="INVOICE", invoice_id="772966", vendor_name="Durial Bureautique",
        currency="EUR", total_amount=428.53, language="fr", confidence=0.95,
    )
    dup_complete = ExtractedDocument(
        doc_type="INVOICE", invoice_id="772966", vendor_name="Durial Bureautique",
        currency="EUR", total_amount=428.53, language="fr", confidence=0.95,
    )

    assert is_implicit_continuation(p6_incomplete, p7_complete) is True
    assert is_implicit_continuation(p7_complete, dup_complete) is False
    