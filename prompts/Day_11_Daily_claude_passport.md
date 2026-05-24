# VIJAY'S AI ARCHITECT ROADMAP — MENTOR CONTEXT (v3)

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

**Phase**: Month 1 | Week 2 | Day 10 | Session A
**Calendar date**: 2026-05-23
**Machine**: Home laptop
**Available time today**: 90 minutes

**Session type** — pick one:

- [ ] Full session (45+ min) — build something real
- [ ] Short burst (15–30 min) — concept reading / light review only
- [x] Double session (90+ min) — completing today's task AND tomorrow's task (mark both days done)
- [ ] Catch-up session — fixing a blocker from a previous session
- [ ] Skip day — logging intentional skip (see skip rules below)
- [ ] Weekly recap (Sunday) — no code, review + forward planning only

---

## Flexible Day Rules (read this section once a week)

### Doubling up (extra time available)
- If you have 90+ min, you MAY complete 2 consecutive days' tasks in one session.
- Log both day numbers as done in the Tracker (e.g., "Day 8 + Day 9 completed 2026-05-21").
- Commit once with a message covering both days: `Day 08+09: [what was built]`
- Do NOT skip ahead more than 2 days in a single session. Quality over pace.
- The next session picks up from the correct next day — do not skip that too.

### Skipping a day (no time available)
- One skip = fine, no action needed. Resume next available slot.
- Two consecutive skips = add a note in "Current Blockers" so the next session has context.
- **Three consecutive skips = mandatory protocol reset**: do NOT attempt to catch up. Mark the current week as "partial," restart from the first incomplete day of that week. Catching up on a 45-min schedule creates a debt spiral.
- Track your skip count below in the "Skip counter" field.

### Week integrity rule
- A week "counts" if: you completed at least 3 of 5 days AND pushed at least one commit to GitHub that week.
- A week does NOT count if: zero commits, regardless of how much you read.
- If a week doesn't count: it resets — you redo that week's uncompleted days first before moving to the next week.

---

## What I Last Completed

**Last session date**: 2026-05-23
**Last machine used**: Home laptop
**Last GitHub commit message**: `Day 10: LangChain Chroma retriever wired — 1.5/3 retrievals correct (PyMuPDF fragmentation confirmed as upstream blocker)`
**Skip counter this week**: [0 / 1 / 2 — reset to 0 every Monday]
**Days completed this week so far**: Day 10

**What actually got done** (one paragraph, honest):
Took the raw ChromaDB query script from Day 9 and replaced it with LangChain's `Chroma`
vectorstore wrapper. Instead of manually encoding the question into a vector and calling
`collection.query()`, I now call `vectorstore.as_retriever().invoke(question)` and get back
LangChain `Document` objects. Hit a significant environment blocker first: the venv was built
on a corrupted Python 3.13 installation where `token_hex` was missing from the stdlib `secrets`
module, which broke `huggingface_hub` deep in the import chain. Rebuilt the venv from scratch
using Python 3.12. After that, the LangChain retriever wired cleanly and returned correct chunks
for the test questions.


---

## Today's Planned Task

**Roadmap day(s) being worked**: Day 11

**Task description**:
**Task**: Connect the LangChain retriever to an LLM via `RetrievalQA` or an LCEL chain.
Cold start: open `scripts/query_langchain.py`. Confirm retriever returns `Document` objects
correctly. Then open LangChain docs for `RetrievalQA.from_chain_type()` — this is the first
day the system produces a natural language answer, not just a retrieved chunk.

**Definition of done for today**:


**Modified task (if short session)**:


---

## Current Blockers

**Blocker** (one sentence, exact):
`ImportError: cannot import name 'token_hex' from 'secrets'` — traced to a corrupted Python 3.13
installation on the system. `token_hex` is a stdlib function present since Python 3.6; its absence
confirmed the Python install itself was broken, not the packages. Attempted `pip install sentence-transformers` inside the venv first (no effect — package was present). Called venv Python
directly via full path to isolate the error from PATH issues. Confirmed broken stdlib. Fix: deleted
venv, installed Python 3.12, rebuilt venv from `requirements.txt`, reinstalled all packages.
Retriever ran cleanly after rebuild.

## Any machine update?

Installed VSCode in Home Laptop - as Cursor IDE is hell slow- not allowinf copy-paste in Git Bash terminals. So hereafter , I will work in VSCode in both work and home laptop machine.


**Time already spent on this blocker**: 75 minutes
**What I already tried**: 
**20-min rule**: If stuck for 20+ min with no progress, stop coding and paste the exact error + this context to Claude. Never spend 45 min fighting one error.

---

## Accuracy / Progress Metrics

| Metric | Value |
|---|---|
| RAGAS score | N/A until Month 2 |
| AWS deployed | No |
| Cert status | Not started |
| GitHub streak | 10 days (Day 6 work done in Day 5) |
| Mood/energy | 8 |
| Skip counter this week | 0 |
| Weeks fully completed | 1 |

---

## Weekly Recap Protocol (run every Sunday)

**Instructions**: On Sunday evening, paste this section into Claude with the following filled in. Claude will generate a structured recap for you.

```
WEEKLY RECAP REQUEST — Week 1, 2 of Month 1
Days attempted this week: Day 6,7,8,9,10,11
Days actually completed: Day 6,7,8,9,10,11
GitHub commits this week:
(On May 24, 2026) - Commit for certain files not commited on yesterday.
(On May 23, 2026) - Day 10: LangChain Chroma retriever wired — 1.5/3 retrievals correct (PyMuPDF fragmentation confirmed as upstream blocker).
(On May 22, 2026) - Added Chroma architecture and Day 10 prompt. and Day 09: ChromaDB ingest + query — 3 chunks ingested, 2/3 retrievals correct, Q3 thin-margin known blocker.
(On May 21, 2026) - Day 08: generate_embeddings.py — all-MiniLM-L6-v2, 384-dim vectors, cosine sim verified, retrieval test on total-due query. and A small made in prompts folder! Not of much importance.
(On May 20, 2026) - Day 07: chunk_invoice_text.py — 1000-char/100-overlap chunking, keyword search across 3 chunks verified, ADR folder scaffolded and Day 07 - Session A: chunk_invoice_text.py — 3 chunks from 2579 chars, 100-char overlap verified, keyword search functional, identified retrieval noise problem on repeated pages.
(On May 19, 2026) - 
Day 06 - Session B: install PyMuPDF stack + parse_invoice_pdf.py extracts raw text from PDF → invoice_raw_text.txt
`main.py explaination was added for self future study.
Day 05 - Session A: FastAPI endpoint serves flagged_invoices.csv as JSON → auditor becomes a service.
Day 05 - Session A: FastAPI endpoint serves flagged_invoices.csv as JSON → auditor becomes a service. And also, freeze requirements.txt with fastapi + uvicorn.
Last commit of the day
Day 04 - Session B: Obsidian mock .md file commit.
Day 04 - Session B: create sample DB + audit query flags invoices > vendor avg → flagged_invoices.csv
(On May 18, 2026) - fix: resolve .gitignore merge conflict` and `Day 04 - Session A : Got an architect perspective on a AWS blog on Intelligent Document Processing (IDP)
(On May 17, 2026) - day03: obsidian daily note + concept links updated`, `day03: sqlite window functions — rank, deviation, gap audit queries` and `obsidian: update day-02 log,
Concepts I think I understand: The reason I asked this , was that, when I do, it is like easy, but when I try to rememeber! Nothing flashes in my mind. I am very concerned. If this is my way of learning things, I may forget all. So I want a good mix of theory and code. The code must be explained, so that, I will understand, what I am doing?
Concepts I'm still fuzzy on: All
Biggest win: Following consistency
Biggest fail or blocker: Need to check my setup runs without issue next day.
Time spent (approximate): 15 hours
```

**What Claude will return in the recap**:
1. ✅ **Completed task summary** — what each day's task built toward, in plain English
2. 🔁 **Concept consolidation** — the 2–3 core ideas from this week stated cleanly (so they stick)
3. ⚠️ **Gap analysis** — what you marked fuzzy + what I think you actually missed based on the commits
4. 📚 **Extra references** — 3–5 specific links/resources to fill gaps from this week (not generic)
5. 📅 **Next week preview** — what Week [Y+1] expects you to already know, so you can front-load
6. 🧠 **One architecture question** — a single interview-grade question from this week's concepts, with model answer, to keep pattern-library habit alive
7. 🔴 **Carry-forward items** — anything from this week that must be revisited before Month 2

---

## End-of-Session Checklist (fill BEFORE closing Obsidian)

- [x] `git pull` done at START of session
- [x] `pip freeze > requirements.txt` run if any new package was installed this session
- [x] `git push` done at END of session (even if code is broken — broken commits are valid)
- [x] Commit message format: `Day [NN] - Session [A/B]: [one line of what was built]`
- [ ] If doubling up: `Day [NN]+[NN+1] - [what was built across both]`
- [x] Obsidian daily note updated (3 sentences minimum)
- [ ] One `[[concept-link]]` added if a new concept was learned
- [ ] Skip counter updated if today was a skip
- [x] Tomorrow's task identified (write it in "Today's Planned Task" now, so cold start tomorrow is fast)

---

> **Guardrail**: Never open this file without filling the "Session Context" block first.
> **Guardrail**: Never close this file without completing the End-of-Session Checklist.
> **Guardrail**: If skip counter hits 3 on any week, do not move forward. Reset that week.
> **Guardrail**: Sunday recap is not optional — it is the only mechanism that prevents concept rot.
> **Guardrail**: If machine = Work laptop, Claude will generate the full Obsidian daily log at session end without being asked.

== END CONTEXT ==
> "Pick up from here. Here is my session type and available time. Give me the right-sized task."
