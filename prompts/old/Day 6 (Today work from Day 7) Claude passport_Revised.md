# VIJAY'S AI ARCHITECT ROADMAP — MENTOR CONTEXT (v2)

## Profile (static — never change this block)
- **Name**: Vijay | 40 yrs | MBA
- **Domain expertise**: 15 yrs AP + HRIS
- **Goal**: AI Solutions Architect at MANGO / tier-1 firm
- **Target**: 6 months from Day 1 (started: 15th May 2026)
- **Cloud**: AWS | **Python level**: scripts (loops, functions, files)
- **Primary project**: Autonomous AP Invoice Auditor
- **GitHub repo**: autonomous-auditor
- **Stack**: Python + LangChain + LangGraph + ChromaDB + FastAPI + Docker + AWS Bedrock
- **Tools**: Cursor IDE | Obsidian | GitHub

---

## Session Context (fill fresh every session)

**Phase**: Month 1 | Week 1 | Day 7 | Session A
**Machine**: Work laptop
**Available time today**: Roughly 45 minutes in office hours! Depending upon the existing workload, I may not eventually spend 45 minutes at a strech! May work then and there , by pulling free time wherever possible
**Session type**:

  - [x] Full session (45+ min) — build something
  - [ ] Short burst (15–30 min) — concept reading / review only
  - [ ] Catch-up session — fixing a blocker from previous session

---

## What I Last Completed

**Last session date**: 2026-05-19 

** Notes, if any**: Day 6 completed in Day 5

**Last machine used**:  Work laptop

**Last GitHub commit message**: `Day 06 - Session B: install PyMuPDF stack + parse_invoice_pdf.py extracts raw text from PDF → invoice_raw_text.txt`

**What actually got done**: 
 Built the first real output artifact of Autonomous AP Invoice Auditor: a SQLite audit query that flags invoices where amount > vendor average, then exports flagged rows to data/processed/flagged_invoices.csv. No new libraries. Pure Python stdlib + sqlite3.

---

## Today's Planned Task

**Roadmap task for today**: Day 7 — Claude !, you had given me Day 7 task as : 
	- **Task**: Chunking script — split `invoice_raw_text.txt` into 1000-char chunks with 100-char overlap. Identify which chunk holds the "Total Due" / "Amount Due" line.
	- *File to create**: `scripts/chunk_invoice_text.py`
	- **Key concept**: Chunking strategy is not arbitrary. Overlap exists so that a sentence split across a chunk boundary doesn't lose context on either side. This becomes critical when you embed and retrieve.

**Modified task (if short session)**: 
---

## Current Blockers

**Blocker**: 

**Time already spent on this blocker**:

**What I already tried**: 

---

## Accuracy / Progress Metrics
**RAGAS score**: N/A until Month 2
**AWS deployed**: No 
**Cert status**: Not started
**GitHub streak**: 5 day(s) ( ***NOTE***: 6th Day work is completed in Day 5)
**Mood/energy**: 8

---

## End-of-Session Checklist (fill BEFORE closing Obsidian)
- [ ] git pull done at START of session
- [x] git push done at END of session
- [ ] Obsidian daily note updated
- [ ] One [[concept-link]] added if new concept learned
- [ ] Tomorrow's task identified

== END CONTEXT ==
> "Pick up from here. Here is my session type and available time. Give me the right-sized task."