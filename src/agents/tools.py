"""
Reusable deterministic & multimodal tools for the AP Auditor Agent (and Week 3 MCP server).
"""

import os
import sqlite3
import time
from pathlib import Path
from typing import Any

import chromadb
import fitz  # PyMuPDF
from chromadb.config import Settings
from dotenv import load_dotenv
from google import genai
from google.genai import types

from src.agents.schemas import VisionRecoveryResult
from src.audit.rules import DEFAULT_DB, run_audit
from src.config import CHROMA_DIR, SAMPLE_INVOICES_DIR
from src.ingestion.pipeline import COLLECTION_NAME

load_dotenv()

PRIMARY_MODEL = "gemini-3.5-flash-lite"
FALLBACK_MODEL = "gemini-3.8-flash"


def _get_genai_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing from environment / .env")
    return genai.Client(api_key=api_key)


def load_audited_invoice(invoice_id: str, db_path: Path = DEFAULT_DB) -> dict[str, Any] | None:
    """Fetch a single invoice with its deterministic SQL audit flags."""
    for row in run_audit(db_path):
        if str(row.get("invoice_id")) == str(invoice_id):
            return row
    return None


def get_vendor_history(vendor_name: str, db_path: Path = DEFAULT_DB) -> list[dict[str, Any]]:
    """Return chronological peer invoices/credit memos for a given vendor from SQLite."""
    if not vendor_name:
        return []
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            """
            SELECT invoice_id, doc_type, invoice_date, currency, total_amount, pages, audit_flags
            FROM extracted_invoices
            WHERE vendor_name = ?
            ORDER BY invoice_date ASC, id ASC
            """,
            (vendor_name,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def retrieve_document_evidence(
    invoice_id: str,
    chroma_dir: Path = CHROMA_DIR,
    max_chars: int = 1500,
) -> list[dict[str, Any]]:
    """Fetch raw invoice text & metadata from ChromaDB using native where filtering."""
    client = chromadb.PersistentClient(
        path=str(chroma_dir),
        settings=Settings(anonymized_telemetry=False),
    )
    col = client.get_collection(COLLECTION_NAME)
    res = col.get(where={"invoice_id": str(invoice_id)}, include=["documents", "metadatas"])
    evidence: list[dict[str, Any]] = []
    for doc_text, meta in zip(res.get("documents") or [], res.get("metadatas") or []):
        evidence.append({
            "metadata": meta,
            "excerpt": doc_text[:max_chars],
        })
    return evidence


def recover_vendor_via_vision(
    source_file: str,
    pages_str: str,
    pdf_dir: Path = SAMPLE_INVOICES_DIR,
) -> VisionRecoveryResult:
    """
    Render the first page of a MISSING_VENDOR_NAME invoice to PNG via PyMuPDF
    and ask Gemini Vision to read the seller/vendor name from the graphic logo/header.
    """
    pdf_path = pdf_dir / source_file
    if not pdf_path.exists():
        raise FileNotFoundError(f"Source PDF not found: {pdf_path}")

    first_page_num = int(str(pages_str).split(",")[0].strip())
    doc = fitz.open(str(pdf_path))
    try:
        pix = doc[first_page_num - 1].get_pixmap(dpi=200)
        png_bytes = pix.tobytes("png")
    finally:
        doc.close()

    '''prompt = (
        "Inspect this invoice image carefully. Extract ONLY the SELLER / VENDOR company name "
        "(usually in the top header or graphic logo). Do NOT return the buyer ('SOLD TO' / 'SHIP TO'). "
        "If no seller name is visible anywhere on the page, return null."
    )'''
    prompt = (
        "Inspect this invoice image carefully. Extract ONLY the SELLER / VENDOR company name "
        "(usually in the top header or graphic logo). Ignore decorative shapes, circular borders, "
        "or emblems around letters — transcribe only the actual text characters. "
        "Do NOT return the buyer ('SOLD TO' / 'SHIP TO'). If no seller name is visible, return null."
    )
    image_part = types.Part.from_bytes(data=png_bytes, mime_type="image/png")

    client = _get_genai_client()
    last_err: Exception | None = None
    for model in (PRIMARY_MODEL, FALLBACK_MODEL):
        for attempt in range(3):
            try:
                resp = client.models.generate_content(
                    model=model,
                    contents=[prompt, image_part],
                    config=types.GenerateContentConfig(
                        temperature=0.0,
                        response_mime_type="application/json",
                        response_schema=VisionRecoveryResult,
                    ),
                )
                return VisionRecoveryResult.model_validate_json(resp.text)
            except Exception as exc:
                last_err = exc
                msg = str(exc)
                if "429" in msg or "503" in msg or "UNAVAILABLE" in msg:
                    time.sleep(2.0 * (attempt + 1))
                    continue
                break
    raise RuntimeError(f"Vision vendor recovery failed: {last_err}")