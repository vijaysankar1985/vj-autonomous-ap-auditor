"""
End-to-end Track B -> Track A ingestion pipeline with checkpoint caching.
Extracts structured invoices from a PDF batch, merges implicit multi-page
continuations, runs deterministic math checks, stores structured rows in
SQLite, and indexes enriched documents in ChromaDB.
"""

import dataclasses
import json
import sqlite3
import time
from pathlib import Path

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

from src.config import CHROMA_DIR, PROCESSED_DIR, RAW_DIR, SAMPLE_INVOICES_DIR
from src.ingestion.extractor import extract_document
from src.ingestion.schemas import ExtractedDocument
from src.ingestion.splitter import split_pdf_to_documents

EXTRACTED_DB = RAW_DIR / "extracted_invoices.db"
CACHE_PATH = PROCESSED_DIR / "extraction_cache.json"
COLLECTION_NAME = "invoice_documents"


def check_arithmetic(doc: ExtractedDocument) -> list[str]:
    """Deterministic math & completeness audit (never trust LLM arithmetic)."""
    flags: list[str] = []
    if not doc.vendor_name:
        flags.append("MISSING_VENDOR_NAME")
    if doc.doc_type == "CREDIT_MEMO":
        flags.append("IS_CREDIT_MEMO")

    item_totals = [abs(it.line_total) for it in doc.line_items if it.line_total is not None]
    if item_totals and doc.subtotal is not None:
        calc_sub = round(sum(item_totals), 2)
        if abs(calc_sub - abs(doc.subtotal)) > 0.02:
            flags.append(f"LINE_SUM_MISMATCH(calc={calc_sub}, stated={doc.subtotal})")

    if doc.subtotal is not None and doc.tax_amount is not None and doc.total_amount is not None:
        calc_total = round(abs(doc.subtotal) + abs(doc.tax_amount), 2)
        if abs(calc_total - abs(doc.total_amount)) > 0.02:
            flags.append(f"TOTAL_MISMATCH(calc={calc_total}, stated={doc.total_amount})")

    return flags


def is_implicit_continuation(prev: ExtractedDocument, curr: ExtractedDocument) -> bool:
    """
    True when curr continues prev without an explicit 'Page k/N' marker.
    Guardrail: requires prev.total_amount is None so two complete duplicate
    invoices sharing an invoice_id are NEVER silently merged.
    """
    return (
        bool(prev.invoice_id)
        and prev.invoice_id == curr.invoice_id
        and prev.doc_type == curr.doc_type
        and prev.total_amount is None
    )


def _combine_logical_docs(prev_ldoc, curr_ldoc):
    merged_pages = [*prev_ldoc.pages, *curr_ldoc.pages]
    merged_text = f"{prev_ldoc.raw_text}\n\n{curr_ldoc.raw_text}"
    if dataclasses.is_dataclass(prev_ldoc):
        return dataclasses.replace(prev_ldoc, pages=merged_pages, raw_text=merged_text)
    if hasattr(prev_ldoc, "model_copy"):
        return prev_ldoc.model_copy(update={"pages": merged_pages, "raw_text": merged_text})
    return type(prev_ldoc)(
        source_file=prev_ldoc.source_file,
        pages=merged_pages,
        raw_text=merged_text,
    )


def load_cache() -> dict[str, dict]:
    if CACHE_PATH.exists():
        return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
    return {}


def save_cache(cache: dict[str, dict]) -> None:
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    CACHE_PATH.write_text(json.dumps(cache, indent=2), encoding="utf-8")


def _extract_or_load(ldoc, cache: dict[str, dict], label: str, sleep_after: float = 0.0) -> ExtractedDocument:
    pages_str = ",".join(map(str, ldoc.pages))
    cache_key = f"{ldoc.source_file}:pages={pages_str}"
    if cache_key in cache:
        print(f"[2/4] Loaded cached {label} (pages {ldoc.pages})")
        return ExtractedDocument.model_validate(cache[cache_key])

    print(f"[2/4] Extracting {label} (pages {ldoc.pages})...")
    extracted = extract_document(ldoc.raw_text)
    cache[cache_key] = extracted.model_dump()
    save_cache(cache)
    if sleep_after > 0:
        time.sleep(sleep_after)
    return extracted


def init_sqlite(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.execute("DROP TABLE IF EXISTS extracted_invoices")
    conn.execute("""
        CREATE TABLE extracted_invoices (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            source_file     TEXT NOT NULL,
            pages           TEXT NOT NULL,
            doc_type        TEXT NOT NULL,
            invoice_id      TEXT,
            vendor_name     TEXT,
            buyer_name      TEXT,
            invoice_date    TEXT,
            due_date        TEXT,
            po_number       TEXT,
            currency        TEXT NOT NULL,
            subtotal        REAL,
            tax_amount      REAL,
            total_amount    REAL,
            language        TEXT NOT NULL,
            confidence      REAL NOT NULL,
            audit_flags     TEXT NOT NULL,
            line_items_json TEXT NOT NULL
        )
    """)
    conn.commit()
    return conn


def run_batch(pdf_path: Path, pace_seconds: float = 4.5) -> None:
    logical_docs = split_pdf_to_documents(pdf_path)
    print(f"[1/4] Split {pdf_path.name} into {len(logical_docs)} logical document(s).")

    cache = load_cache()

    # Pass 1: Extract each split document (cache-backed)
    pass1_pairs = []
    for i, ldoc in enumerate(logical_docs, start=1):
        sleep = pace_seconds if i < len(logical_docs) else 0.0
        extracted = _extract_or_load(ldoc, cache, f"doc {i}/{len(logical_docs)}", sleep_after=sleep)
        pass1_pairs.append((ldoc, extracted))

    # Pass 2: Merge implicit multi-page continuations (e.g. missing 'Page 2/2')
    final_pairs = []
    for ldoc, extracted in pass1_pairs:
        if final_pairs and is_implicit_continuation(final_pairs[-1][1], extracted):
            prev_ldoc, _ = final_pairs[-1]
            merged_ldoc = _combine_logical_docs(prev_ldoc, ldoc)
            merged_extracted = _extract_or_load(
                merged_ldoc,
                cache,
                f"merged continuation #{extracted.invoice_id}",
            )
            final_pairs[-1] = (merged_ldoc, merged_extracted)
        else:
            final_pairs.append((ldoc, extracted))

    # Pass 3: Deterministic audit + persist to SQLite & ChromaDB
    conn = init_sqlite(EXTRACTED_DB)
    embedder = SentenceTransformer("all-MiniLM-L6-v2")
    client = chromadb.PersistentClient(
        path=str(CHROMA_DIR),
        settings=Settings(anonymized_telemetry=False),
    )
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    col = client.create_collection(name=COLLECTION_NAME, metadata={"hnsw:space": "cosine"})

    ids, docs_text, embeddings, metadatas = [], [], [], []

    for i, (ldoc, extracted) in enumerate(final_pairs, start=1):
        pages_str = ",".join(map(str, ldoc.pages))
        flags = check_arithmetic(extracted)

        conn.execute(
            """
            INSERT INTO extracted_invoices (
                source_file, pages, doc_type, invoice_id, vendor_name, buyer_name,
                invoice_date, due_date, po_number, currency, subtotal, tax_amount,
                total_amount, language, confidence, audit_flags, line_items_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                ldoc.source_file, pages_str, extracted.doc_type, extracted.invoice_id,
                extracted.vendor_name, extracted.buyer_name, extracted.invoice_date,
                extracted.due_date, extracted.po_number, extracted.currency,
                extracted.subtotal, extracted.tax_amount, extracted.total_amount,
                extracted.language, extracted.confidence, json.dumps(flags),
                json.dumps([it.model_dump() for it in extracted.line_items]),
            ),
        )

        ids.append(f"doc_{i}")
        docs_text.append(ldoc.raw_text)
        embeddings.append(embedder.encode(ldoc.raw_text).tolist())
        metadatas.append({
            "source_file": ldoc.source_file,
            "pages": pages_str,
            "doc_type": extracted.doc_type,
            "invoice_id": extracted.invoice_id or "UNKNOWN",
            "vendor_name": extracted.vendor_name or "UNKNOWN",
            "currency": extracted.currency,
            "total_amount": float(extracted.total_amount or 0.0),
            "invoice_date": extracted.invoice_date or "UNKNOWN",
            "language": extracted.language,
        })
        print(
            f"      -> {extracted.doc_type} #{extracted.invoice_id} | {extracted.vendor_name} "
            f"| pages {ldoc.pages} | {extracted.currency} {extracted.total_amount} | flags={flags}"
        )

    conn.commit()
    conn.close()

    col.add(ids=ids, documents=docs_text, embeddings=embeddings, metadatas=metadatas)
    print(f"\n[3/4] Saved {len(ids)} structured rows -> {EXTRACTED_DB}")
    print(f"[4/4] Indexed {col.count()} enriched docs -> ChromaDB '{COLLECTION_NAME}'")


if __name__ == "__main__":
    run_batch(SAMPLE_INVOICES_DIR / "BATCH_OF_MIXED_INVOICES.pdf")