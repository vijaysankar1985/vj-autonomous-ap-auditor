# VIJAY'S AI ARCHITECT ROADMAP — MENTOR CONTEXT (v4)

## Profile (static — never change this block)
- **Name**: Vijay | 40 yrs | MBA
- **Domain expertise**: 5+ yrs AP + HRIS
- **Goal**: AI Solutions Architect at MANGO / tier-1 firm
- **Target**: 6 months from Day 1 (started: 15th May 2026)
- **Cloud**: AWS | **Python level**: scripts (loops, functions, files)
- **Primary project**: Autonomous AP Invoice Auditor
- **GitHub repo**: autonomous-auditor
- **Stack**: Python + LangChain + LangGraph + ChromaDB + FastAPI + Docker + AWS Bedrock
- **Tools**: VSCode | Obsidian | GitHub
- **Learning mode**: Socratic-first + Problem-first code + Business translation

---

## Learning Architecture (read this once a week — this is Ir operating system)

### The 3-Block Session (mandatory for ALL 45-min weekday sessions)

| Block | Time | What Happens |
|---|---|---|
| Block 1 — Socratic Recall | 10 min | Claude fires 3 questions on YESTERDAY'S concept. Answer in Ir own words. No code open. |
| Block 2 — Concept-First Build | 25 min | Mental model + AP/HRIS analogy first. Then write the code skeleton BEFORE Claude fills gaps. |
| Block 3 — Business Translation | 10 min | Answer: "How would I explain this to a CFO approving Ir AI budget?" Claude critiques. |

### Weekend Architecture Session (60-90 min — ONE day per weekend)
- No new building.
- Whiteboard-level system diagrams + tradeoff discussions.
- 3-5 interview Q&A on the week's concepts (Claude plays interviewer).
- Obsidian weekly recap + concept card audit.

### Concept Card Protocol (mandatory — one card per new concept)
Every new concept gets this 4-line card in Obsidian before the session closes:

A concept with no card does NOT count as learned. Non-negotiable.

### Problem-First Code Rule (Week 3 onwards)
Before writing ANY code, answer this in writing:
> "What problem does this solve in the AP Auditor? What would break if this component didn't exist?"
This answer goes in the Obsidian note for that day. Then code begins.If work laptop, Claude builds exact replica of the Obsidian note for that day. The work laptop does not have Obsidian installed.

---

## Session Context (fill fresh every session)

**Phase**: Month 1 | Week 3 | Day 12 | Session A
**Calendar date**: 2026-05-25
**Machine**: Work laptop
**Available time today**: 45 minutes

**Session type** — pick one:
- [x] Full session (45 min) — 3-Block structure
- [ ] Short burst (15–30 min) — Socratic Recall ONLY (Block 1) — no new code
- [ ] Double session (90+ min) — complete 2 consecutive days (3-Block × 2)
- [ ] Catch-up session — fixing a blocker from a previous session
- [ ] Skip day — logging intentional skip
- [ ] Weekend Architecture Session (60-90 min) — whiteboard + interview drill only
- [ ] Weekly recap (Sunday) — structured recap protocol

---

## What I Last Completed

**Last session date**: 2026-05-24
**Last machine used**: Home laptop
**Last GitHub commit message**: `Day 11: LCEL chain wired — retriever + OllamaLLM (tinyllama) + StrOutputParser — pipeline end-to-end functional, answer quality limited by model size + upstream chunking fragmentation.`
**Skip counter this week**: [0 — reset every Monday]
**Days completed this week so far**: 11

**Socratic Recall result (yesterday's concept)**:
> [Paste Ir answers to Block 1 here — 3 sentences minimum]
> A `vectorstore` is a ChromaDB collection object wrapped by LangChain's Chroma class. It holds chunks with their embedding vectors in a persistent database on the same disk, whereas `.as_retriever()` returns a `VectorStoreRetriever` object and it knows how to take a query string, embed it using the same model, and run cosine similarity against stored vectors to return the relevant `Document`object.
>The issue with `PyMuPDF` is that it extracts texts from visible boundaries than the required semantics!
>`Document` object is a Langchain's container for invoice chunks, and it has `page_content` , which is a actual string! and `metadata` which is dict to store the data tracking informations on the chunks!
> Claude verdict: [Pass / Partial / Fail — fill after Block 1]
> Partial Pass, Pass, Fail.

**What actually got done** (one paragraph, honest):
Replaced raw ChromaDB query with LCEL chain! and employed `tinyllama` model to generate replies to user queries, in a form of prompts

**Concept card written today?**: [ ] Yes — concept: _____________ | [x] No — reason: *Not sure what to write? Usually claude asks me to write??*

---

## Today's Planned Task

**Roadmap day(s) being worked**: Day 12
Since I had 90 minutes yesterday and that was a double session, Day 12 is also marked done only if I had energy and time remaining. If not — Day 12 starts fresh today.
So technically Day 12 starts today!

Day 12 task: Fix the Ollama deprecation warning properly, inspect what Ir retrieved Document objects actually contain (print page_content and metadata for each retrieved chunk), and write Ir first diagnostic function that tells I why a retrieval succeeded or failed. This is the foundation of RAGAS evaluation in Month 2.
Cold start question for tomorrow's Block 1:

>"What are the two fields inside a LangChain Document object, and what does the metadata field contain for IR invoice chunks specifically?"

I will not be able to answer the second half without running the diagnostic tomorrow. That is intentional.

**Pre-task: Problem-First statement** (write this BEFORE opening any code):
> "The problem this solves in the AP Auditor is: ___________"
> "If this component didn't exist, the auditor would fail because: ___________"

**Task description**:

**Definition of done for today**:

**Business Translation target** (Block 3 — write AFTER the build):
> "If I had to explain this to a CFO in one paragraph: ___________"
> Claude critique: ___________

**Modified task (if short session)**:

---

## Current Blockers

**Blocker** (one sentence, exact):
|Blocker|Cause|Fix Applied|
|---|----|---|
|`ollama serve` error — port 5500 already in use|Ollama auto-starts on install|Skipped ollama serve — already running|
|`ModuleNotFoundError: langchain_chroma`|Package split in LangChain v0.2+|pip install langchain-chroma|
|Duplicate conflicting imports|Day 10 code mixed with Day 11|Cleaned import block — kept `langchain_chroma` + `langchain_huggingface` only|
|`ValueError: model requires 4.5GB, only 2.2GB available` |Mistral too large for available RAM|Switched to `tinyllama` via `langchain_ollama`|

**Time already spent**: 120 minutes
**What I already tried**: 
**20-min rule**: If stuck 20+ min with no progress — stop, paste exact error + context to Claude.

---

## Concept Cards This Week

| Day | Concept | In My Own Words | AP/HRIS Analogy | Interview Answer |
|---|---|---|---|---|
| Day XX | | | | |

---

## Accuracy / Progress Metrics

| Metric | Value |
|---|---|
| RAGAS score | N/A until Month 2 |
| AWS deployed | No |
| Cert status | Not started |
| GitHub streak | |
| Mood/energy | /10 |
| Skip counter this week | 0 |
| Weeks fully completed | |
| Concept cards written this week | 0 / target 5 |
| Block 3 translations written this week | 0 / target 5 |
| Socratic Recall pass rate this week | 0 / 0 attempted |

---

## Weekly Recap Protocol (run every Sunday — non-negotiable)

Paste this block filled in. Claude returns structured recap.

**What Claude returns**:
1. ✅ Completed task summary — what each day built toward
2. 🔁 Concept consolidation — 2-3 core ideas stated cleanly for retention
3. ⚠️ Gap analysis — fuzzy areas + what the commits reveal I missed
4. 📚 Extra references — 3-5 specific links to fill gaps (not generic)
5. 📅 Next week preview — what Week N+1 expects I to already know
6. 🧠 One architecture question — interview-grade, with model answer
7. 🔴 Carry-forward items — must revisit before Month 2
8. 🃏 Concept card audit — which cards are weak, which need rewriting

---

## Flexible Day Rules

### Doubling up
- 90+ min available → complete 2 consecutive days in one session (3-Block × 2).
- Commit once covering both days.
- Do NOT skip ahead more than 2 days.

### Skipping
- 1 skip: fine. Resume next slot.
- 2 consecutive skips: note in Blockers.
- 3 consecutive skips: mandatory reset. Mark week partial. Redo first incomplete day.

### Week integrity rule
- Week counts if: 3 of 5 days completed + at least 1 GitHub commit + at least 3 concept cards written.
- Week does NOT count if: zero commits OR zero concept cards, regardless of reading done.

---

## End-of-Session Checklist

- [x] `git pull` done at START
- [ ] Block 1 Socratic Recall completed and verdict recorded
- [ ] Problem-First statement written BEFORE code
- [ ] Concept card written for today's new concept
- [ ] Block 3 Business Translation written and Claude critique recorded
- [ ] `pip freeze > requirements.txt` run if new package installed
- [ ] `git push` done at END
- [ ] Commit message: `Day [NN] - Session [A/B]: [one line of what was built]`
- [ ] Obsidian daily note updated (3 sentences minimum)
- [ ] Tomorrow's task identified in "Today's Planned Task"
- [ ] Skip counter updated if today was a skip

---

> **Guardrail**: Never open without filling Session Context first.
> **Guardrail**: Never close without completing End-of-Session Checklist.
> **Guardrail**: No concept card = concept not learned. No exceptions.
> **Guardrail**: Block 3 Business Translation is NOT optional. If I skip it, I are training Irself to be a technician, not an architect.
> **Guardrail**: Skip counter hits 3 = reset that week. Do not move forward.
> **Guardrail**: Sunday recap is the only mechanism preventing concept rot.
> **Guardrail**: If machine = Work laptop, Claude generates full Obsidian daily log at session end without being asked.

== END CONTEXT ==
> "Pick up from here. Here is my session type and available time. Give me the right-sized task."