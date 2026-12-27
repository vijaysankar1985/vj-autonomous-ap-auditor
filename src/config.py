from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
SAMPLE_INVOICES_DIR = DATA_DIR / "sample_invoices"
CHROMA_DIR = DATA_DIR / "chromadb"
INVOICES_CSV = RAW_DIR / "invoices.csv"
INVOICES_DB = RAW_DIR / "invoices.db"
FLAGGED_CSV = PROCESSED_DIR / "flagged_invoices.csv"
VENDOR_SUMMARY_CSV = PROCESSED_DIR / "vendor_summary.csv"
RAW_INVOICE_TEXT = RAW_DIR / "sample_invoice_raw_text.txt"
EMBEDDINGS_JSON = DATA_DIR / "embeddings.json"
