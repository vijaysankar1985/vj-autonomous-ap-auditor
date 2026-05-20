# scripts/create_sample_pdf.py
from reportlab.pdfgen import canvas
import os

OUTPUT_PATH = "data/raw/sample_invoice.pdf"
os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)

c = canvas.Canvas(OUTPUT_PATH)
c.drawString(100, 750, "INVOICE")
c.drawString(100, 720, "Vendor: Infosys Ltd")
c.drawString(100, 700, "Invoice No: INV-2026-001")
c.drawString(100, 680, "Amount Due: USD 28,000.00")
c.drawString(100, 660, "Due Date: 2026-04-15")
c.save()
print(f"[DONE] PDF created at: {os.path.abspath(OUTPUT_PATH)}")