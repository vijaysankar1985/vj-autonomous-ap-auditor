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

**Phase**: Month [1] | Week [2] | Day [8] | Session [A]
**Calendar date**: [2026-05-21]
**Machine**: [Work laptop]
**Available time today**: 45 minutes

**Session type** — pick one:

- [x] Full session (45+ min) — build something real
- [ ] Short burst (15–30 min) — concept reading / light review only
- [ ] Double session (90+ min) — completing today's task AND tomorrow's task (mark both days done)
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

**Last session date**: [2026-05-20]
**Last machine used**: [Work]
**Last GitHub commit message**: `Day 07: chunk_invoice_text.py — 1000-char/100-overlap chunking, keyword search across 3 chunks verified, ADR folder scaffolded`
**Skip counter this week**: [0 / 1 / 2 — reset to 0 every Monday]
**Days completed this week so far**: Day 7

**What actually got done** (one paragraph, honest):
> **What I built**:
scripts/chunk_invoice_text.py — splits invoice_raw_text.txt into 1000-char 
chunks with 100-char overlap. Keyword search identifies which chunk holds 
the target financial field.

> Output verified**:
- 2,579 chars loaded across 4 pages
- 3 chunks created
- Overlap confirmed: Chunk 1 starts at char 900, not 1000
- Keyword "total" / "sub total" found in chunks [0, 1, 2]

> Key concept locked**:
Overlap exists so sentences split across chunk boundaries don't lose context 
on either side. Without overlap, a value like "Total: USD $37.50" split across 
two chunks means neither chunk is semantically complete for retrieval.

> What broke / what I noticed**:
PyMuPDF missed PAID/UNPAID/CANCELLED image stamps on the test PDF. 
These are the most critical fields in AP auditing. Text-layer extraction 
alone is insufficient for real-world invoice corpora.

> ADR seed**:
ADR-001 — PyMuPDF vs Unstructured.io — to be written Friday.
Folder created: docs/adr/

---

## Today's Planned Task

**Roadmap day(s) being worked**: Day [8]

**Task description**:
> Read: what is text-embedding-3-small vs BGE-M3? Sign up for OpenAI API. Generate first embedding vector from today's chunks.

**Definition of done for today**:
> 

**Modified task (if short session)**:
> Can O sign for Google Gemini API instead (I do not have credit card, as on date, and cannot subscribe to OpenAI as of now)

---

## Current Blockers

**Blocker** (one sentence, exact):
> PyMuPDF missed PAID/UNPAID/CANCELLED image stamps on the test PDF. These are the most critical fields in AP auditing. Text-layer extraction 
alone is insufficient for real-world invoice corpora.

**Time already spent on this blocker**: 30 minutes
**What I already tried**: Did not try anything, as PyMuPDF is trade-off to some sopasthicated PDF extractor.
**20-min rule**: If stuck for 20+ min with no progress, stop coding and paste the exact error + this context to Claude. Never spend 45 min fighting one error.

---

## Accuracy / Progress Metrics

| Metric | Value |
|---|---|
| RAGAS score | N/A until Month 2 |
| AWS deployed | No |
| Cert status | Not started |
| GitHub streak | 7 days (Day 6 work done in Day 5) |
| Mood/energy | 7 |
| Skip counter this week | 0 |
| Weeks fully completed | 1 |

---

## Weekly Recap Protocol (run every Sunday)

**Instructions**: On Sunday evening, paste this section into Claude with the following filled in. Claude will generate a structured recap for you.

```
WEEKLY RECAP REQUEST — Week [Y] of Month [X]
Days attempted this week: [e.g., Day 6, 7, 8, 9]
Days actually completed: [e.g., Day 6, 7, 9 — Day 8 skipped]
GitHub commits this week: [paste commit messages, one per line]
Concepts I think I understand: [brief list]
Concepts I'm still fuzzy on: [brief list]
Biggest win: [one sentence]
Biggest fail or blocker: [one sentence]
Time spent (approximate): [total hours this week]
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

- [ ] `git pull` done at START of session
- [ ] `pip freeze > requirements.txt` run if any new package was installed this session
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
