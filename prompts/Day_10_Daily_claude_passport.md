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

**Phase**: Month 1 | Week 2 | Day 9 | Session A
**Calendar date**: 2026-05-23
**Machine**: Home laptop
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

**Last session date**: 2026-05-22
**Last machine used**: Work laptop
**Last GitHub commit message**: `Day 09: ChromaDB ingest + query — 3 chunks ingested, 2/3 retrievals correct, Q3 thin-margin known blocker`
**Skip counter this week**: [0 / 1 / 2 — reset to 0 every Monday]
**Days completed this week so far**: Day 9

**What actually got done** (one paragraph, honest):
- Two scripts that together complete the first functional RAG storage layer for the Autonomous AP Auditor:
`scripts/ingest_chromadb.py` — Reads data/embeddings.json (the parallel-array format saved by Day 8's generate_embeddings.py), reconstructs chunk objects by zipping chunk_texts and embeddings arrays, creates a persistent ChromaDB collection named invoice_chunks with cosine similarity space (hnsw:space: cosine), and ingests all 3 chunks with generated IDs (chunk_0, chunk_1, chunk_2). Collection persists to disk at data/chromadb/.
`scripts/query_chromadb.py` — Connects to the existing ChromaDB collection, loads all-MiniLM-L6-v2 via sentence-transformers, encodes the incoming question string at runtime into a 384-dim vector, queries ChromaDB for the top-1 nearest chunk by cosine distance, and returns the chunk text with its distance score. Ran 3 test questions against it and printed results.


---

## Today's Planned Task

**Roadmap day(s) being worked**: Day 10

**Task description**:
**Task**: Wire LangChain's retriever interface on top of today's ChromaDB collection. Replace the raw `collection.query()` call with a `Chroma LangChain vectorstore` object and a `RetrievalQA` or `as_retriever()` chain. The query function you wrote today becomes the foundation — tomorrow it gets wrapped in LangChain abstractions that will connect directly to the LLM in Week 3.<br>
**Cold start instruction for tomorrow**: Open `scripts/query_chromadb.py`. Confirm `data/chromadb/` directory exists and is non-empty. Then open LangChain docs for `Chroma` vectorstore integration — `python.langchain.com/docs/integrations/vectorstores/chroma`. Start from the "*Load from existing collection*" pattern, not "*create new.*"
**Definition of done for today**:


**Modified task (if short session)**:


---

## Current Blockers

**Blocker** (one sentence, exact):
|Blocker|Status|Action|
|:---:|:---:|:---:|
|Symlinks warning on Windows (HuggingFace cache)|Open|Non-blocking. Accept disk overhead until Dev Mode enabled.|
|Chunk similarity not following adjacent > non-adjacent order|Open|Confirmed cause: invoice text homogeneity, not chunking logic error.|
|PyMuPDF text fragmentation causing thin retrieval margins|Open — **critical**|Q3 retrieval failure today is a direct consequence. Must fix chunking strategy before Month 2 evaluation.|
|HuggingFace unauthenticated request warning|Open|Non-blocking. Rate-limited but functional. Set `HF_TOKEN` env var when convenient.|


**Time already spent on this blocker**: 25 minutes
**What I already tried**: 
**20-min rule**: If stuck for 20+ min with no progress, stop coding and paste the exact error + this context to Claude. Never spend 45 min fighting one error.

---

## Accuracy / Progress Metrics

| Metric | Value |
|---|---|
| RAGAS score | N/A until Month 2 |
| AWS deployed | No |
| Cert status | Not started |
| GitHub streak | 9 days (Day 6 work done in Day 5) |
| Mood/energy | 8 |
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
