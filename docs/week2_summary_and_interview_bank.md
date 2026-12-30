# Autonomous AP Invoice Auditor — Week 2 Cumulative Summary & Model Interview Question Bank

**Repository:** `vj-autonomous-ap-auditor` | **Current Milestone:** Week 2 Complete | **Verification:** 10/10 `pytest` Passing  
**Target Event:** Google 5-Day AI Evaluation Intensive on Kaggle (January 25–29, 2027)

---

## 1. Project Vision, Mission & Architectural North Star

### Vision
Build a **zero-hallucination, audit-ready Accounts Payable (AP) intelligence system** that automates multi-country, multi-currency invoice ingestion, anomaly detection, multimodal recovery, and CFO-ready audit triage without ever trusting a Large Language Model to perform financial arithmetic or ungrounded approvals.

### Mission
Deliver an end-to-end, portfolio-grade **Autonomous AP Invoice Auditor** that:
1. Converts messy, mixed-language, multi-page PDF invoice batches into validated relational records (SQLite) and searchable semantic memory (ChromaDB).
2. Enforces **deterministic financial controls** (duplicate detection, split-billing gap analysis, currency-safe outlier math, line-item reconciliation) in SQL and Python.
3. Orchestrates **conditional, cost-aware agentic investigation** (invoking multimodal Vision only when text extraction flags `MISSING_VENDOR_NAME`) via a **LangGraph state machine** that emits machine-readable **JSON execution traces**.
4. Exposes standardized **MCP tools** (Week 3) and validates end-to-end reliability via an external-judge `pytest` suite and a synthetic golden benchmark (Week 4) ready for Google's **5-Day AI Evaluation Intensive**.

### Architectural North Star
> **"LLMs extract, route, and explain; deterministic SQL and Python calculate and audit; humans confirm ambiguous multimodal recoveries."**

### 4-Week Execution Roadmap

| Week | Focus | Core Deliverable | Status |
| :--- | :--- | :--- | :--- |
| **Week 1** | Track B → Track A Bridge | Structured PDF ingestion, implicit continuation merge, SQLite + ChromaDB dual sink, deterministic SQL audit rules, live FastAPI, 7/7 `pytest` | **Complete (`f2142c1`)** |
| **Week 2** | Agentic Orchestration & Traces | 4-node LangGraph AP Auditor (`load_and_audit` → conditional Gemini Vision logo recovery → `gather_evidence` → `synthesize_verdict`), JSON traces, 10/10 `pytest` | **Complete** |
| **Week 3** | Standardized Tooling | MCP Server (`src/mcp_server/`) wrapping SQLite, ChromaDB, audit, and Vision tools + CLI runner | **Next** |
| **Week 4** | Evaluation & Hardening | 15–20 synthetic golden AP test cases in `evals/` → plug into Kaggle 5-Day AI Evaluation Intensive | Planned |

---

## 2. Cumulative Project Summary (Weeks 1–2 of 4)

### Week 1 — Structured Ingestion Bridge, Deterministic SQL Audit & Live FastAPI
- **Clean Architecture & Hygiene:** Restructured legacy scripts into `src/` (`src/config.py` centralizing all paths, `archive-day14-baseline` tag preserved at `13d8766`, clean direct-dependency `requirements.txt`, `.env` and binary DBs gitignored).
- **Track B → Track A Ingestion (`src/ingestion/`):**
  - `schemas.py` (Pydantic v2 `LineItem` & `ExtractedDocument`), `splitter.py` (PyMuPDF explicit `Page k/N` merger), `extractor.py` (`gemini-3.5-flash-lite` primary + `gemini-3.8-flash` fallback, `temperature=0.0`, 429/503 exponential backoff, positive-magnitude credit memo contract).
  - `pipeline.py`: Checkpoint-cached (`extraction_cache.json`) 3-pass pipeline with **Pass 2 `is_implicit_continuation`** (`prev.invoice_id == curr.invoice_id` and `prev.total_amount is None`), merging French 2-page `#772966` (Pages 6–7) and eliminating `LINE_SUM_MISMATCH` (`flags=[]`), while persisting 11 clean logical docs to both SQLite (`extracted_invoices.db`) and ChromaDB (`invoice_documents`, native `where` verified).
- **Deterministic SQL Audit & FastAPI (`src/audit/rules.py`, `src/api/main.py`):**
  - 4 deterministic controls: ingestion flag rollup, exact duplicate `(invoice_id, doc_type)`, `< 7 day` vendor gap (`INVOICE` only via `LAG()`), and currency-safe vendor outlier (`GROUP BY vendor_name, currency`, `inv_count >= 2`, `> 1.5x` average).
  - Batch result: **11 total | 8 flagged | 3 clean** (caught same-day `#764084` and 1-day `#681426` gaps on `Durial Bureautique`, 5 US `MISSING_VENDOR_NAME` docs, and 2 `IS_CREDIT_MEMO` docs).
  - Live FastAPI `0.2.0` wired directly to `src.audit.rules` (`/`, `/invoices`, `/flagged-invoices`, `/flagged-invoices/{invoice_id}`).

### Week 2 — 4-Node LangGraph AP Auditor Agent, Conditional Gemini Vision & Structured Traces
- **Agent Contracts (`src/agents/schemas.py`):** Strict Pydantic v2 models for `TraceStep` (node, tool, status, duration_ms, summary, UTC timestamp), `VisionRecoveryResult` (`recovered_vendor_name`, `confidence`, `evidence_note`), and `AuditVerdict` (`action` in `APPROVE | HOLD_FOR_REVIEW | REJECT | REQUEST_VENDOR_INFO`, `risk_level`, `rationale`, `evidence_cited`, `recommended_next_step`).
- **Reusable Tool Layer (`src/agents/tools.py`):** Four clean tools built to serve both LangGraph (Week 2) and MCP (Week 3):
  - `load_audited_invoice()` (deterministic SQLite + SQL audit rules),
  - `get_vendor_history()` (chronological peer invoices from SQLite),
  - `retrieve_document_evidence()` (ChromaDB native `where={"invoice_id": ...}`),
  - `recover_vendor_via_vision()` (renders target PDF page at 200 DPI via PyMuPDF → PNG bytes → Gemini Vision structured JSON).
- **4-Node LangGraph State Machine (`src/agents/auditor_graph.py`):**
  - `load_and_audit` → conditional router (`route_after_load`) → `vision_recover_vendor` (**only** when `MISSING_VENDOR_NAME` is in `flags`) → `gather_evidence` → `synthesize_verdict` (wraps ChromaDB text in `<document_evidence>` prompt-injection delimiters, `temperature=0.0`).
  - Uses LangGraph's `Annotated[list[dict], operator.add]` reducer to accumulate an append-only trace and exports `data/processed/traces/trace_<invoice_id>.json`.
- **Live Dual-Branch Verification & Major Calibration Discovery:**
  - **`#123598` (`vision_invoked: true`, 4 nodes, `7951.2 ms`):** Triggered Vision recovery, returned `HOLD_FOR_REVIEW` (`MEDIUM`), and wrote `trace_123598.json`.
  - **`#764084` (`vision_invoked: false`, 3 nodes, `5460.0 ms`):** Skipped Vision completely, pulled `history_rows=4` + `chroma_docs=1` in 310 ms, cited exact figures (`457.84 EUR`, `329.0 EUR` avg, `gap_days=0` vs `#772966`), returned `HOLD_FOR_REVIEW` (`MEDIUM`), and wrote `trace_764084.json`.
  - **Uncalibrated Vision Confidence Finding (Week 4 Eval Gold):** Human inspection of Page 2 confirmed the real vendor is **`MJ Complete Office Supply`** (corroborated by `ACCOUNT # MJ1186`), whereas Gemini Vision read **`OMJ COMPLETE OFFICE SUPPLY`** at `0.99–1.0` confidence (mistaking a circular graphic border around the logo for a leading letter `O`) even at 200 DPI with an explicit shape-ignore prompt. This empirically validates why Vision-recovered vendors must **never** auto-approve and must route to `HOLD_FOR_REVIEW`.
- **External-Judge Test Suite (`10/10 pytest` Passing):** Added `tests/test_agent.py` (3 offline `monkeypatch` tests verifying both conditional routing branches, unknown-invoice graceful termination, and trace JSON persistence with zero API spend).

---

## 3. Week 2 Comprehensive Model Interview Question Bank

### Level 1: Easy — LangGraph Fundamentals, Tools & Traces

**Q1. Why did we use LangGraph (`StateGraph`) instead of a single LLM prompt or a simple sequential Python chain?**  
*Model Answer:* AP auditing requires **conditional branching** and **explicit state transitions**: invoices with `MISSING_VENDOR_NAME` must invoke multimodal Vision recovery, while invoices with known vendors must skip Vision to save latency and tokens, and missing invoice IDs must terminate cleanly without calling an LLM. `StateGraph` makes those branches explicit, inspectable, and testable.

**Q2. What is `AuditState` (`TypedDict`) in `auditor_graph.py`, and how do nodes communicate?**  
*Model Answer:* `AuditState` is the shared typed state dictionary passed through the graph. Each node receives the current state and returns a **partial dictionary** containing only the keys it updates; LangGraph merges those updates into the running state before passing it to the next node.

**Q3. Why is `trace` annotated as `Annotated[list[dict[str, Any]], operator.add]` instead of a plain `list`?**  
*Model Answer:* Without a reducer, returning `{"trace": [new_step]}` from a node would **overwrite** previous nodes' trace entries. Annotating with `operator.add` tells LangGraph to **append** each node's returned list to the existing `trace`, guaranteeing a complete, ordered execution log across all nodes.

**Q4. Why did we separate `src/agents/tools.py` from `src/agents/auditor_graph.py`?**  
*Model Answer:* Separating tools from orchestration keeps business/data-access functions pure, unit-testable in isolation, and directly reusable across interfaces—in Week 3, our **MCP server** will expose these exact same tool functions without duplicating SQLite, ChromaDB, or PyMuPDF logic.

**Q5. Why did we use the `google-genai` SDK directly inside LangGraph nodes instead of installing `langchain-google-genai`?**  
*Model Answer:* We already had a verified, zero-conflict `google-genai` client with structured Pydantic output (`response_schema`), retry logic, and model fallback (`gemini-3.5-flash-lite` → `gemini-3.8-flash`). Calling `google-genai` directly avoids extra wrapper layers and transitive dependency conflicts while keeping full control over request configs and trace timing.

**Q6. What fields does every `TraceStep` record, and why are execution traces essential for Google's 5-Day AI Evaluation Intensive?**  
*Model Answer:* Each `TraceStep` logs `node`, `tool`, `status` (`OK | SKIPPED | ERROR`), `duration_ms`, `summary`, and UTC `timestamp`. Evaluating an agent requires more than checking the final answer—evaluators inspect the **trajectory** (Did it call the right tools? Did it skip Vision when unnecessary? Where was latency spent? Did the final verdict cite actual tool outputs?).

**Q7. How does `tests/test_agent.py` run in milliseconds with zero Gemini API calls?**  
*Model Answer:* It uses `pytest`'s `monkeypatch` fixture to substitute deterministic stubs for `load_audited_invoice`, `recover_vendor_via_vision`, `get_vendor_history`, `retrieve_document_evidence`, and `_call_verdict_llm`. That lets us assert exact graph routing, error handling, and trace serialization offline in CI without burning API quota or introducing flaky network tests.

---

### Level 2: Moderate — Conditional Routing, Multimodal Fallback & Verdict Grounding

**Q8. Walk through `route_after_load()` in `auditor_graph.py`. What are its three possible outcomes and why does each exist?**  
*Model Answer:*
1. `"end"` (routes to `END`) when `error` is set or `invoice_record` is `None` — prevents downstream nodes and LLMs from running on missing data.
2. `"vision"` (routes to `vision_recover_vendor`) when `"MISSING_VENDOR_NAME"` is in `invoice_record["flags"]` — triggers PyMuPDF + Gemini Vision logo recovery.
3. `"evidence"` (routes directly to `gather_evidence`) when the vendor is already known — skips Vision completely, cutting latency (~3.3s saved on `#764084`) and multimodal token cost.

**Q9. How does `recover_vendor_via_vision()` turn a PDF page into a Gemini Vision call without writing temporary PNG files to disk?**  
*Model Answer:* PyMuPDF (`fitz`) opens the source PDF, renders `doc[first_page_num - 1].get_pixmap(dpi=200)` in memory, and exports raw PNG bytes via `pix.tobytes("png")`. Those bytes are wrapped directly in `types.Part.from_bytes(data=png_bytes, mime_type="image/png")` and passed alongside the prompt to `client.models.generate_content(...)`—zero temp-file clutter or cleanup leaks.

**Q10. Why does `gather_evidence_node` run AFTER `vision_recover_vendor_node` rather than in parallel with it?**  
*Model Answer:* Because `get_vendor_history(vendor)` depends on `resolved_vendor_name`. If `vision_recover_vendor_node` recovers a vendor name that already exists in SQLite, running `gather_evidence_node` afterward lets it query that vendor's historical invoices before `synthesize_verdict` makes a decision.

**Q11. How does `_call_verdict_llm()` defend against prompt injection hidden inside vendor PDF text?**  
*Model Answer:* Two safeguards: (1) Raw invoice text from ChromaDB is isolated inside explicit `<document_evidence>` XML delimiters with a system instruction to treat it strictly as untrusted source data and ignore any instructions inside it, and (2) structured output (`response_schema=AuditVerdict`) restricts the model to a fixed enum of actions (`APPROVE | HOLD_FOR_REVIEW | REJECT | REQUEST_VENDOR_INFO`), and the deterministic `flags` come from SQLite (`<verified_audit_record>`), never from the LLM.

**Q12. Compare the live latency breakdown of `#123598` vs `#764084`. What does the trace reveal about performance bottlenecks?**  
*Model Answer:*
- On `#123598` (`7951 ms` total): deterministic `load_and_audit` took `20.4 ms`, Vision took `3280.6 ms`, `gather_evidence` took `3324.7 ms` (cold ChromaDB client load), and verdict synthesis took `1267.7 ms`.
- On `#764084` (`5460 ms` total): `load_and_audit` took `5.5 ms`, `gather_evidence` took `309.9 ms` (warm ChromaDB), Vision was skipped (`0 ms`), and verdict synthesis took `5128.8 ms`.
- **Takeaway:** Deterministic SQLite/ChromaDB tools are sub-second (<350 ms warm); >90% of end-to-end latency is LLM network round-trips—making conditional Vision skipping and caching the highest-leverage optimizations.

**Q13. Why does `test_graph_skips_vision_when_vendor_present` attach a `fail_if_called` stub to `recover_vendor_via_vision` instead of only checking `vision_invoked is False`?**  
*Model Answer:* Checking `vision_invoked is False` only verifies the trace summary; attaching `fail_if_called` (`raise AssertionError(...)`) proves at runtime that the Vision function was **never even invoked**, catching regressions where a developer accidentally calls Vision outside the tracked node.

**Q14. Why does `run_auditor()` return a structured dictionary AND persist `trace_<invoice_id>.json` instead of printing directly from inside nodes?**  
*Model Answer:* Pure, side-effect-free nodes are composable and testable. Separating graph execution from trace persistence (`save_trace=True/False`) lets tests run cleanly without touching disk, lets the CLI print formatted JSON, and lets Week 3's MCP server return the exact same structured payload to external clients.

---

### Level 3: Difficult — Calibration, Failure Modes & Real-World Edge Cases

**Q15. Explain the `OMJ COMPLETE OFFICE SUPPLY` vs `MJ Complete Office Supply` finding on `#123598`. Why did raising DPI to 200 and adding a border-ignore prompt STILL return `OMJ` at `0.99` confidence?**  
*Model Answer:* Vision-language models encode stylized circular emblems/rings tightly fused with initials as a single visual token resembling an `O` (`OMJ`). Crucially, **LLM self-reported confidence (`0.99`–`1.0`) is poorly calibrated**—it reflects token likelihood, not ground-truth OCR accuracy. Prompt engineering alone cannot guarantee 100% accuracy on stylized graphic logos. The engineering fix is architectural, not prompt-based:
1. Never auto-approve Vision-recovered vendors—route to **`HOLD_FOR_REVIEW`**.
2. Cross-check Vision output against a deterministic **Vendor Master table** using fuzzy string matching (e.g., rapidfuzz / Levenshtein) AND corroborating text cues like `ACCOUNT # MJ1186` (whose `MJ` prefix resolves `OMJ` → `MJ Complete Office Supply`).

**Q16. In `#123598`'s live trace, `gather_evidence` returned `Vendor='OMJ COMPLETE OFFICE SUPPLY' | history_rows=0`. What downstream failure does that illustrate?**  
*Model Answer:* **Entity-resolution cascade failure.** Because Vision returned `"OMJ COMPLETE OFFICE SUPPLY"` (and SQLite stored `vendor_name=NULL` for all 5 US invoices anyway), an exact `WHERE vendor_name = ?` lookup returns `0` historical rows—meaning any `SHORT_VENDOR_GAP` or `AMOUNT_OUTLIER` across those 5 `MJ Complete Office Supply` invoices remains invisible until the recovered vendor names are normalized against a canonical Vendor Master ID (`vendor_id`) and written back before re-running SQL audit rules!

**Q17. Look at `Action guide` in `_call_verdict_llm()`: could the LLM still output `APPROVE` on a `FLAGGED` invoice if it misinterprets the prompt?**  
*Model Answer:* Yes—prompt rules are **soft constraints**, not hard invariants. To make `APPROVE` impossible on flagged invoices, you add a **deterministic post-verdict policy guardrail** right after `_call_verdict_llm()` (e.g., `if invoice_record["status"] == "FLAGGED" and verdict.action == "APPROVE": override to HOLD_FOR_REVIEW and log GUARDRAIL_OVERRIDE in trace`). Never rely solely on prompt instructions for financial compliance gates.

**Q18. What happens in `auditor_graph.py` if `recover_vendor_via_vision()` raises a `RuntimeError` after exhausting retries (e.g., Gemini API outage)?**  
*Model Answer:* Currently the exception propagates and aborts the run. In a resilient production node, you catch `RuntimeError`, record `status="ERROR"` in `TraceStep`, set `vision_recovery=None`, and gracefully continue to `gather_evidence` → `synthesize_verdict` so the agent degrades cleanly to **`REQUEST_VENDOR_INFO`** instead of crashing the batch worker!

**Q19. Why did `gather_evidence_node` take `3324 ms` on `#123598` vs `309 ms` on `#764084`?**  
*Model Answer:* `retrieve_document_evidence()` currently instantiates `chromadb.PersistentClient(...)` fresh on every call. The first process run pays cold-start SQLite/HNSW index initialization and OS disk cache warm-up (~3 seconds); subsequent runs hit warm OS page cache (~300 ms). In a long-running service (FastAPI or MCP server), caching the `PersistentClient` as a module-level singleton eliminates repeated client init overhead.

**Q20. Notice `trace_<invoice_id>.json` overwrites the file if the same invoice is audited twice. When is that desirable vs problematic?**  
*Model Answer:* Overwriting `trace_<invoice_id>.json` is convenient during local development so `data/processed/traces/` stays tidy. In production or multi-run evaluations (comparing prompt v1 vs prompt v2 on Kaggle), overwriting destroys historical comparison data—you should include a `run_id` or UTC timestamp (`trace_<invoice_id>_<run_id>.json`) or store traces in an append-only table/JSONL log keyed by `(run_id, invoice_id, model_version, prompt_hash)`.

---

### Level 4: System Expert — Production Agent Architecture, HITL & Evaluation Design

**Q21. How would you add true Human-in-the-Loop (HITL) pause-and-resume to this LangGraph agent so an AP analyst can confirm `OMJ` → `MJ Complete Office Supply` and resume the exact graph execution?**  
*Model Answer:* Use LangGraph's built-in **Checkpointer** (`SqliteSaver` / `PostgresSaver`) + `interrupt()` (or `interrupt_before=["gather_evidence"]` when `vision_recovery` is present):
1. `vision_recover_vendor` recovers `"OMJ COMPLETE OFFICE SUPPLY"` and pauses the graph thread (`thread_id=invoice_id`), persisting full state to Postgres.
2. The AP UI displays the cropped logo image alongside the proposed vendor name and `ACCOUNT # MJ1186`.
3. The analyst edits/confirms `"MJ Complete Office Supply"`, triggering `graph.invoke(Command(resume={"confirmed_vendor": "MJ Complete Office Supply"}), config={"configurable": {"thread_id": invoice_id}})`.
4. The graph resumes deterministically from `gather_evidence` with the human-verified vendor name, updates the ledger, and completes `synthesize_verdict` with full audit lineage.

**Q22. How do you solve the Entity-Resolution Cascade problem (Q16) across a batch of 5 logo-only invoices from the same vendor?**  
*Model Answer:* Run **ingestion-time enrichment before batch-level SQL audit**:
1. Pass 1 text extraction identifies the 5 `MISSING_VENDOR_NAME` invoices.
2. A batch Vision recovery step resolves their logos and maps each candidate string through a **deterministic Vendor Master resolver** (exact alias table + fuzzy match + account-number prefix lookup like `MJ1186` → `VEND-MJ-001`).
3. Persist `canonical_vendor_id` and `vendor_resolution_source` (`TEXT | VISION_MATCHED | UNRESOLVED`) into SQLite.
4. Only *then* run `src/audit/rules.py`—now `LAG()` gap detection and currency-safe outlier math work seamlessly across all 5 `MJ Complete Office Supply` invoices too!

**Q23. Design a multi-dimensional evaluation rubric for this LangGraph agent for Google's 5-Day AI Evaluation Intensive.**  
*Model Answer:* Evaluate across **four independent layers** using the saved `trace_<invoice_id>.json` files:
1. **Trajectory / Tool-Routing Accuracy (Deterministic):** Did `vision_invoked` match ground truth (`True` iff `MISSING_VENDOR_NAME`, `False` otherwise)? Did node sequence match expected path? Zero unnecessary Vision calls = 100% routing efficiency.
2. **Decision / Policy Accuracy (Deterministic):** Exact match or confusion matrix on `verdict.action` (`APPROVE`, `HOLD_FOR_REVIEW`, `REJECT`, `REQUEST_VENDOR_INFO`) and `risk_level` against human-labeled golden cases.
3. **Faithfulness & Citation Grounding (LLM-as-Judge + Regex/Numeric Verifier):** Every number, date, flag, and peer invoice ID in `rationale` and `evidence_cited` must exist verbatim in `invoice_record`, `vendor_history`, or `vision_recovery` (zero hallucinated figures).
4. **Adversarial & Calibration Stress Tests:** Logo OCR noise (`OMJ` vs `MJ` must still output `HOLD_FOR_REVIEW`, never `APPROVE`), embedded PDF prompt injection inside `<document_evidence>`, and missing/corrupted invoice IDs (`error` cleanly populated, `verdict=None`).

**Q24. What are the trade-offs between a fixed deterministic `StateGraph` (what we built) vs a ReAct / autonomous tool-calling loop where the LLM decides which tools to call?**  
*Model Answer:*
- **Fixed `StateGraph` (Workflow Agent):** Predictable latency, bounded token cost, guaranteed execution of mandatory compliance controls (`load_and_audit` always runs first), trivial to unit-test every edge, and SOX-auditable. Trade-off: less flexible for open-ended investigative queries.
- **ReAct / Autonomous Loop:** Flexible for novel, unanticipated follow-up questions (e.g., "check if this vendor's address matches an employee's home address"), but prone to tool-call loops, skipped mandatory checks, higher token burn, and non-deterministic trajectories.
- **Architect's choice for AP:** Use a **deterministic `StateGraph` backbone** for mandatory compliance controls, and reserve bounded ReAct sub-nodes only for optional deep-dive investigation steps with a strict `max_iterations` cap.

**Q25. How would you instrument this agent for production observability (OpenTelemetry / LangSmith) without leaking sensitive invoice PII to third-party SaaS tracers?**  
*Model Answer:*
- Never ship raw vendor bank details, tax IDs, or invoice text to external SaaS telemetry.
- Log **structural metadata and redacted summaries** (`node`, `tool`, `duration_ms`, `status`, `model_id`, `token_counts`, `invoice_id_hash`, `flags`) to an internal OpenTelemetry collector (Grafana Tempo / Cloud Trace / BigQuery).
- Store full unredacted audit traces inside your own VPC-isolated encrypted storage (GCS/S3 with KMS + IAM retention policy) so internal auditors can replay any decision while external telemetry stays 100% PII-free.

**Q26. Looking ahead to Week 3 (MCP Server): why expose `src/agents/tools.py` over Model Context Protocol (MCP) instead of only keeping them as Python imports or FastAPI REST endpoints?**  
*Model Answer:* FastAPI REST endpoints serve traditional web apps and ERP webhooks, but require custom client glue and hand-written tool schemas for every AI host. An **MCP server** exposes self-describing, typed tool contracts (`list_tools`, JSON schemas, structured outputs) over a standard protocol—so **any** MCP-compatible client (our LangGraph agent, Gemini CLI, Claude Desktop, or an IDE copilot) can discover and invoke `audit_invoice`, `get_vendor_history`, and `recover_vendor_via_vision` with zero custom integration code.
