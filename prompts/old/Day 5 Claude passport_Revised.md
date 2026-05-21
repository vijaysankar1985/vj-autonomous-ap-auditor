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

**Phase**: Month 1 | Week 1 | Day 5 | Session B
**Machine**: Work laptop
**Available time today**: Roughly 45 minutes in home hours! Depending upon the existing workload, I may not eventually spend 45 minutes at a strech! May work then and there , by pulling free time wherever possible
**Session type**:

  - [x] Full session (45+ min) — build something
  - [ ] Short burst (15–30 min) — concept reading / review only
  - [ ] Catch-up session — fixing a blocker from previous session

---

## What I Last Completed

**Last session date**: 2026-05-19 (Morining at work)

**Last machine used**:  Work laptop

**Last GitHub commit message**: `Day 05 - Session A: FastAPI endpoint serves flagged_invoices.csv as JSON → auditor becomes a service`

**What actually got done**: 
 [[FastAPI]] — ASGI web framework for building APIs in Python. Key points:
- `uvicorn` is the ASGI server that runs FastAPI apps
- `--reload` flag restarts server on file save (dev only)
- `HTTPException` returns proper HTTP error codes (404, 500, etc.)
- `/docs` auto-generates Swagger UI (OpenAPI spec) — zero extra work
- FastAPI is the standard choice for ML/AI service layers because of speed + auto-docs


---

## Today's Planned Task

**Roadmap task for today**: 

**Modified task (if short session)**: Depends upon the task chosen by Claude
🔜 Tomorrow — Day 6
Run `audit_query.py` from inside FastAPI on-demand (live audit via API, not just reading a static CSV). The endpoint triggers the audit and returns results in real-time — that's the next architectural step.

---

## Current Blockers

**Blocker**: 
- [ ] Column name mismatch risk between `flagged_invoices.csv` and `main.py` — checked with `head -1` before writing code
- Python alias issue (ongoing) — using whichever alias works per session

**Time already spent on this blocker**: Roughly 20 to 30 minutes

**What I already tried**: 


---

## Accuracy / Progress Metrics
**RAGAS score**: N/A until Month 2
**AWS deployed**: No 
**Cert status**: Not started
**GitHub streak**: 5 day(s) / Session A
**Mood/energy**: 7

---

## End-of-Session Checklist (fill BEFORE closing Obsidian)
- [x] git pull done at START of session
- [x] git push done at END of session
- [ ] Obsidian daily note updated
- [ ] One [[concept-link]] added if new concept learned
- [ ] Tomorrow's task identified

== END CONTEXT ==
> "Pick up from here. Here is my session type and available time. Give me the right-sized task."