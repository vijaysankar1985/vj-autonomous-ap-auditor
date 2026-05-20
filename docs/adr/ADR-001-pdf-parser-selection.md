# ADR-001: PDF Parser Selection — PyMuPDF over Unstructured.io

**Date**: 2026-05-22  
**Status**: Accepted  
**Author**: Vijay  
**Phase**: Month 1, Week 2  

---

## Context

Need to extract raw text from vendor invoices (multi-page PDFs) as the 
first stage of the Autonomous AP Invoice Auditor pipeline. Invoices include 
structured tables (line items, totals), header metadata (vendor, invoice number, 
date), and in some cases image-based stamps (PAID / UNPAID / CANCELLED).

---

## Decision

Use **PyMuPDF (fitz)** for PDF text extraction at this stage.

---

## Reasons

- Zero external API dependency — runs fully offline, critical given PII 
  sensitivity of AP invoice data
- Fast and lightweight — adequate for single-document extraction at Month 1 scale
- Simple integration — 5 lines of code to extract full text per page
- Sufficient for text-layer PDFs (the majority of vendor invoices from 
  structured ERP systems)

---

## Consequences

### Known limitation discovered on Day 7
PyMuPDF **cannot extract text from image-based stamps**. The test PDF 
(Sample_Invoice_for_Testing.pdf) had four pages with different payment status 
stamps — PAID, UNPAID, REFUNDED, CANCELLED — rendered as image overlays. 
PyMuPDF extracted zero characters from those stamps.

In AP auditing, payment status is one of the highest-priority fields. 
This is a material gap.

### What this means for the roadmap
- Month 1–2: acceptable, since we are building on text-layer PDFs only
- Month 3: must evaluate **AWS Textract** for OCR on image-stamped invoices
- This will become ADR-004 or ADR-005 when that decision is made

---

## Rejected Alternatives

| Option | Reason rejected at this stage |
|---|---|
| Unstructured.io | External dependency, overkill for text-layer PDFs, slower |
| AWS Textract | Requires AWS setup not yet done; costs money per page; Month 3 work |
| pdfminer | Lower-level, more code, no clear advantage over PyMuPDF for this use case |
| pypdf2 | Deprecated in favour of pypdf; weaker text extraction than PyMuPDF |

---

## Revisit Trigger

Revisit this decision when: any invoice in the corpus has a payment status 
field that returns empty string from PyMuPDF extraction.