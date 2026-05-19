"""
parse_invoice_pdf.py
Loads a PDF invoice and extracts raw text using PyMuPDF (fitz).
Week 2 Day 1 — first step of the unstructured → structured pipeline.
"""

import fitz #PyMuPDF
import os

PDF_PATH ="vj-autonomous-ap-auditor/data/sample_invoices/NON-PO_INVOICE_US_MJ_2.pdf"

def extract_text_from_pdf(pdf_path:str)-> str:
    '''This function extracts all texts from all the pages of PDF document. '''
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF Document not found at the path '{pdf_path}'")
    

    doc = fitz.open(filename=pdf_path)
    full_text = []

    for page_num, page in enumerate(doc):
        text = page.get_text()
        full_text.append(f"--- Page {page_num + 1} ---\n {text}")
        print(f"[Page {page_num+1}] Extracted {len(text)} characters.")
    
    doc.close()
    combined = "\n".join(full_text)

    return combined

if __name__ == "__main__":
    raw_text = extract_text_from_pdf(PDF_PATH)
    print("\n=== RAW TEXT OUTPUT ===\n")
    print(raw_text[:2000]) # Just to verify, so I gave first 2000 characters.

    # Save to file for inspection
    output_path = "vj-autonomous-ap-auditor\data\processed\sample_invoice_raw_text.txt"
    with open (output_path, "w", encoding="utf-8") as f:
        f.write(raw_text)
    
    print(f"\n [SAVED] Full text written to the {output_path}")
