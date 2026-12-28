"""
Gemini-powered structured AP document extractor with 429/503 retry + model fallback.
"""

import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

from src.ingestion.schemas import ExtractedDocument

load_dotenv()

PRIMARY_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
FALLBACK_MODEL = os.getenv("GEMINI_FALLBACK_MODEL", "gemini-3.8-flash")

SYSTEM_PROMPT = """You are a precision Accounts Payable (AP) data extraction engine.
Extract fields strictly from the provided document text.
Rules:
- Never invent or guess values. If a field is absent, return null.
- Normalize dates to YYYY-MM-DD when unambiguous.
- Distinguish INVOICE vs CREDIT_MEMO accurately.
- For French invoices: 'Total HT' = subtotal, 'TVA' = tax_amount, 'Total TTC' / 'Net à payer' = total_amount, currency = EUR.
- Preserve exact printed page indicators in page_marker (e.g. '1/2', '2/2').
- For CREDIT_MEMO, store ALL monetary amounts (subtotal, tax_amount, total_amount, line_total) as positive absolute magnitudes; doc_type indicates the credit."""


def extract_document(raw_text: str, model: str = PRIMARY_MODEL) -> ExtractedDocument:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY missing. Add it to your .env file.")

    client = genai.Client(api_key=api_key)
    models_to_try = [model] + ([FALLBACK_MODEL] if model != FALLBACK_MODEL else [])

    last_err: Exception | None = None
    for current_model in models_to_try:
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=current_model,
                    contents=f"{SYSTEM_PROMPT}\n\n--- DOCUMENT TEXT ---\n{raw_text}",
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=ExtractedDocument,
                        temperature=0.0,
                    ),
                )
                return ExtractedDocument.model_validate_json(response.text)
            except Exception as exc:
                last_err = exc
                msg = str(exc)
                if any(code in msg for code in ("429", "503", "UNAVAILABLE", "RESOURCE_EXHAUSTED")):
                    wait = 10 * (attempt + 1)
                    print(f"      [{current_model}] transient error (attempt {attempt+1}/3) — waiting {wait}s...")
                    time.sleep(wait)
                else:
                    raise
        print(f"      Switching from {current_model} to fallback model...")

    raise RuntimeError(f"Extraction failed across all models: {last_err}")