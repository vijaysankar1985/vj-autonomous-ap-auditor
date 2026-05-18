# ARCHITECT'S AUTOPSY — EXECUTION

### Blog: Scalable IDP using Amazon Bedrock | Your Context: AP Autonomous Auditor, 500 invoices/day
---
## PHASE 1 — DISSECTION
### 1. Component Inventory
|Component|Actual Role|Input|Output|Scaling Model|
|:---:    |:---:      |:---:|:---:|:---:         |
|Amazon S3|Raw document store + trigger point + result sink|PDF/image file upload|S3 event notification|Managed, effectively infinite|
|AWS Step Functions|Workflow orchestrator — sequences Lambda calls, manages Map state for parallel page processing, holds callback token for A2I pause/resume|S3 event or API trigger|State machine execution record|Serverless, priced per state transition|
|AWS Lambda (page splitter)|Splits multipage PDF into individual page images using Sharp npm library|Multipage PDF from S3|N individual page image files back to S3|Serverless, 15-min max execution.|
|AWS Lambda (Bedrock invoker)|Calls Bedrock API per page with extraction prompt, receives JSON response|Page image + prompt string|Structured JSON (key-value extracted fields)|Serverless, 15-min max|
|Amazon Bedrock (Claude 3 Haiku)|Vision LLM — reads page image, extracts fields per prompt instruction|Base64 image + text prompt|Unstructured or semi-structured text response|Managed serverless, priced per token|
|AWS Lambda (business rules validator)|Checks extracted JSON against rules stored in Parameter Store — decides A2I routing|Extracted JSON + Parameter Store rules|Boolean: pass → DynamoDB, fail → A2I|Serverless|
|AWS Systems Manager Parameter Store|Stores business rule configuration (which fields are required, validation toggle)|Manual configuration update|Key-value config read by Lambda|Managed|
|Amazon A2I|Human review task queue — presents document + pre-filled extracted data to human reviewer via custom UI|Document image + extracted JSON|Human-corrected JSON + callback token signal|Managed, human-speed|
|Amazon SageMaker (workforce mgmt)|Manages human reviewer identity, work team, and labeling portal — A2I's underlying infrastructure|Worker emails, Cognito pool|Authenticated reviewer access|Managed|
|Amazon Cognito|Authentication for human reviewers accessing A2I labeling portal|Reviewer credentials|JWT token|Managed|
|Amazon DynamoDB|Final structured data store — both auto-extracted and human-reviewed outputs land here|Validated JSON|Persisted item|Managed, serverless|
|AWS Cloud9|Deployment IDE — used to run CDK commands|Source code|Deployed stack|EC2-backed, t3.small|
|AWS CDK|Infrastructure-as-code deployment tool|Python CDK app|CloudFormation stack|CLI tool|
**Total billable services in this pipeline**: 9 (S3, Step Functions, Lambda x3, Bedrock, A2I, DynamoDB, Parameter Store reads).
---
### 2. Data Flow Map
```RAW INPUT
PDF/image uploaded to S3 (uploads/ prefix)
Format: binary PDF or image | Owner: calling application | Size: up to ~50MB+

↓ [SEAM 1: S3 event → Step Functions trigger]

STEP FUNCTIONS — state machine starts
Format: JSON execution input | Owner: Step Functions

↓ [SEAM 2: Step Functions → Lambda page-splitter]

LAMBDA PAGE SPLITTER (Sharp library)
Splits PDF into N individual page images
Format: PNG/JPEG per page → written back to S3
State change: unstructured document → individual page images

↓ [SEAM 3: S3 → Lambda Bedrock invoker, via Map state]

LAMBDA BEDROCK INVOKER (runs N times in parallel via Map state)
Reads each page image from S3
Converts to base64
Calls Bedrock API with extraction prompt
Format going in: base64 image + text prompt
Format coming out: raw text response from Haiku

↓ [SEAM 4: Bedrock response → Lambda parsing]

RESPONSE PARSING (within same Lambda or separate)
Converts Haiku text response → structured JSON
State change: unstructured LLM text → structured key-value pairs

↓ [SEAM 5: Extracted JSON → Lambda business rules validator]

BUSINESS RULES VALIDATOR LAMBDA
Reads rules from Parameter Store
Checks extracted JSON fields (presence, non-blank)
Decision: PASS or FAIL

↓ BRANCH A (PASS)          ↓ BRANCH B (FAIL)

DynamoDB write             A2I human review task created
Format: JSON item          Format: document image + pre-filled JSON sent to reviewer UI
Owner: application         Owner: human reviewer

                           ↓ [SEAM 6: A2I → Step Functions callback]

                           Human reviews, corrects, submits
                           Callback token sent to Step Functions
                           Step Functions resumes

                           ↓

                           DynamoDB write (human-corrected JSON)

FINAL STATE: structured data in DynamoDB
```
---
### 3. Decision Points
|Decision Point|Trigger|Condition|Outcome|
|:----:|:---:|:---:|:---:|
|Route to A2I vs DynamoDB|Business rules Lambda|Field missing OR field blank per Parameter Store config|PASS → DynamoDB direct; FAIL → A2I queue|
|Parallel page processing|Step Functions Map state|Number of pages extracted|One Lambda invocation per page, concurrent|
|Human review toggle|Parameter Store `/business_rules/validationrequied`|Value = "yes" or "no"|Entire human review path enabled or bypassed|
---
**Critical observation:** The business rule trigger is a binary flag (`validationrequied` — note the typo in the blog itself, "required" mis-spelled). This is not a confidence score from the LLM. It is a field-presence check. There is no probabilistic scoring. Either a field exists and is non-blank, or it doesn't. That is a brittle decision model.

---

### 4. Dependency Graph
**Critical path** (pipeline stops if any of these fail):
S3 → Step Functions → Lambda (splitter) → S3 → Lambda (Bedrock) → Bedrock API → Lambda (validator) → DynamoDB
**Off critical path** (can fail without stopping pipeline in theory):
- Parameter Store (if Lambda caches last-known rules — but it doesn't appear to)
- A2I (if document passes business rules, A2I is never invoked)
- Cognito (only needed for human reviewer login)

**Single points of failure:** Bedrock API availability. Lambda cold starts. Step Functions execution limits. All three are on the critical path with no stated fallback.

---
## PHASE 2 — FIVE FILTERS

### FILTER 1 — WHERE'S THE MONEY?

**Per-document cost breakdown (500 invoices/day, your scale)**:
|Service|Pricing basis|Estimate per document|Monthly (500/day, 15k/month)|
|:---:|:---:|:---:|:---:|
|S3 storage + requests|~$0.023/GB + $0.0004/1k PUT|~$0.0001|~$1.50|
|Step Functions|$0.025 per 1,000 state transitions; ~10 transitions per doc|~$0.00025|~$3.75|
|Lambda (3 functions)|$0.0000002/request + duration|~$0.0003|~$4.50|
|Bedrock Haiku|Input: $0.00025/1k tokens; Output: $0.00125/1k tokens; ~500 input tokens + ~200 output per page; assume 3-page avg invoice|~$0.00113/page × 3 = ~$0.0034|~$51|
|A2I human review|$0.14 per object reviewed|If 20% of invoices go to A2I: 3,000/month|**$420/month**|
|DynamoDB|On-demand write: $1.25/million writes|~$0.00000125|negligible|
|**TOTAL** (***20% A2I rate***)||~$0.034/doc|~**$481/month**|
|**TOTAL** (***0% A2I rate***)||~$0.005/doc|~**$61/month**|

**The cost cliff is A2I**. At 20% human review rate on 500 invoices/day, A2I costs 7× more than the entire rest of the pipeline combined. If your business rules are poorly tuned and 50% of invoices go to human review, your monthly A2I bill alone hits **$1,050/month** - for a 500 invoice/day MVP. That is not MVP economics.

**What to cut first if budget is halved**: *A2I entirely*. Replace with a simple exception CSV that a human reviews in a spreadsheet. Same outcome, $420/month saved, no SageMaker workforce setup required.

**Cheaper 80% equivalent for your AP Auditor**: Your current stack — SQLite pre-filter + LangGraph + flagged_invoices.csv — already delivers 80% of this pipeline's value at essentially $0 infrastructure cost beyond Bedrock API calls. The architectural pattern is identical; the implementation cost is 95% lower.

---

### FILTER 2 — WHERE'S THE FAILURE SURFACE?
Every handoff, interrogated:
**S3 upload → Step Functions trigger**

- Failure mode: S3 event notification delay (eventual consistency) — Step Functions may not trigger immediately. Under burst upload, events can be delayed or, rarely, dropped.
- Loud or silent? Silent — no error thrown, document just isn't processed.
- Blast radius: one document lost permanently with no alerting.
- Retry: none stated.
- DLQ: not mentioned.

**Step Functions → Lambda page splitter**

- Failure mode: Sharp library fails on corrupted/unusual PDF encoding. Lambda timeout on very large PDFs (50+ pages × image conversion).
- Loud or silent? Lambda throws exception → Step Functions catches it, but what then? No error state handling shown.
- Blast radius: entire document fails, entire execution aborts.
- DLQ: not mentioned.

**Lambda → Bedrock API**

- Failure mode: Bedrock API throttling (Haiku has per-minute token limits per account). Bedrock returns a response that is valid JSON but semantically wrong (Haiku hallucinating a field value).
- Loud or silent? Throttling = loud (HTTP 429). Hallucinated field value = catastrophically silent. The pipeline accepts it, passes business rules, writes wrong data to DynamoDB.
- Blast radius: one page, but if it's the vendor name or invoice amount, corrupted data in your system of record.
- Retry: Lambda can retry, but no bounded retry policy stated.

**Bedrock response → JSON parsing**

- Failure mode: Haiku returns a response that is not parseable as the expected schema. LLMs do not guarantee schema-compliant output without explicit output formatting (JSON mode or tool use).
- Loud or silent? If parsing fails, Lambda throws exception (loud). If parsing succeeds but maps wrong fields, silent.
- This blog does not use Bedrock's structured output / tool use feature. It uses plain text prompting and assumes the output is parseable. That assumption will break in production.

**Business rules validator → A2I**

- Failure mode: Parameter Store read fails (permissions issue, rate limit). Callback token expires (A2I tasks have a configurable timeout — if reviewer doesn't act within the window, token expires and Step Functions execution hangs indefinitely or errors out).
- Loud or silent? Callback token expiry = Step Functions execution stuck in RUNNING state until it times out (1 year maximum). Effectively silent — no alert, no retry, pipeline blocked.
- Blast radius: that document's execution is permanently blocked.

**Worst single silent failure mode in the entire pipeline**: Haiku extracts a wrong invoice amount (e.g., reads $1,200 as $12,000 due to OCR ambiguity in a low-resolution scan), the field is non-blank so business rules PASS, data writes to DynamoDB unchallenged, and your AP system processes a $12,000 payment. No error. No flag. No alert. That is your catastrophic scenario.

---

### FILTER 3 — WHERE ARE THE SEAMS?
|Seam|Data Contract|Schema Owner|Latency (normal / 10x)|Lock-in Risk|Observable?|
|:---:|:---:|:---:|:---:|:---:|:---:|
|S3 → Step Functions|S3 event JSON (fixed AWS schema)|AWS|<1s / <5s|High — S3 event format is AWS-specific|Via CloudTrail, not real-time|
|Step Functions → Lambda|Step Functions input JSON|Developer|<100ms / <500ms|Medium|Via Step Functions console|
|Lambda → S3 (page images)|PNG files, no schema|Developer|200-500ms/page / degrades linearly|Medium|S3 access logs|
|Lambda → Bedrock|Bedrock Messages API JSON|AWS (Anthropic model)|1-3s/page / throttled at 10x|**Extreme** — Haiku-specific prompt engineering|Via CloudWatch|
|Bedrock → Lambda (response)|Unstructured text (no schema guarantee)|**Nobody**|1-3s / degraded|Extreme|Only via Lambda logs|
|Lambda → Parameter Store|SSM GetParameter API|Developer|<50ms / <100ms|Medium|Via CloudTrail|
|Lambda → A2I|A2I StartHumanLoop API JSON|AWS|<1s / unknown at scale|High|Via CloudWatch|
|A2I → Step Functions|Callback token HTTP call|AWS|Human-speed (minutes to hours)|High|Via Step Functions|
|Lambda → DynamoDB|PutItem JSON|Developer|<10ms / <50ms|Medium|Via CloudWatch metrics|

**Most fragile seam**: Bedrock response → Lambda parsing. No schema contract. No schema registry. No output validation. Haiku can and will return responses that break your parser in edge cases — unusual document layouts, mixed languages, handwritten fields, low-contrast scans.

**Deepest vendor lock-in**: Bedrock API + Haiku model. Your prompts are tuned to Haiku's behavior. If you swap to a different model, your extraction accuracy changes unpredictably. If Bedrock is deprecated or repriced, migration requires re-engineering every Lambda that calls it, re-tuning every prompt, and re-validating extraction accuracy.

**Seam to redesign first**: Bedrock response → Lambda. Implement Bedrock tool use (structured output) so the model is forced to return a typed JSON schema. This eliminates the parsing ambiguity entirely.

---

### FILTER 4 — WHAT'S MISSING?
|Missing Element|Present?|Risk Level|Classification|
|:---:|:---:|:---:|:---:|
|Dead letter queue for failed executions|Not mentioned|**CRITICAL**|(a) Genuinely absent|
|CloudWatch alarms / alerting|Not mentioned|**CRITICAL**|(a) Genuinely absent|
|Schema registry / output contract|Not mentioned|**HIGH**|(a) Genuinely absent|
|Data lineage tracking|Not mentioned|HIGH|(a) Genuinely absent for regulated use|
|Idempotency (duplicate document handling)|Not mentioned|**HIGH**|(a) Genuinely absent — upload same PDF twice = two DynamoDB writes|
|Authentication/authorization for S3 uploads|CORS config shown but overly permissive (`AllowedOrigins: *`)|**HIGH**|(a) Present but dangerously misconfigured|
|Rate limiting / Bedrock throttle handling|Not mentioned|HIGH|(a) Genuinely absent|
|Disaster recovery / RTO-RPO|Not mentioned|MEDIUM|(b) Likely handled by AWS service SLAs but not designed for|
|Cost guardrails|Not mentioned|**HIGH**|(a) Genuinely absent — runaway A2I or Lambda loop has no spend cap|
|Audit trail|DynamoDB stores final output but no write history|HIGH|(a) Absent for SOX/AP compliance purposes|
|Test strategy|Not mentioned beyond manual testing with sample PDF|MEDIUM|(a) Genuinely absent|
|Callback token expiry handling|Not mentioned|**CRITICAL**|(a) Genuinely absent|
|Bedrock output validation|Not mentioned|**CRITICAL**|(a) Genuinely absent|
|Multi-tenancy isolation|Not mentioned|MEDIUM|(c) Not applicable to your single-tenant MVP|

**The single most dangerous omission**: No idempotency. In AP processing, a duplicate payment is a financial control failure. If the same invoice PDF is uploaded twice — accidentally or by a vendor — this pipeline processes it twice and writes two DDB records. Whether your downstream system pays twice depends entirely on what consumes DynamoDB. The pipeline itself has no deduplication.

---
### FILTER 5 — WHAT CAN I STEAL?

**Core architectural pattern**: Pipes-and-Filters with an event-driven saga for the human-in-the-loop branch. Each Lambda is a filter. Step Functions is the pipe orchestrator. A2I introduces a saga pattern — a long-running transaction that pauses, waits for an external actor, and resumes.

**Direct mapping to your AP Auditor stack**:
|This Blog|Your AP Auditor|Notes|
|:---:|:---:|:---:|
|S3 upload trigger|Invoice CSV/PDF drop into watched folder or FastAPI endpoint|Same pattern, different ingress|
|Step Functions|LangGraph|Identical role — workflow orchestration|
|Lambda page splitter|Python script (current: sqlite3 query)|Your SQL pre-filter is architecturally equivalent|
|Bedrock / Haiku|Bedrock via your stack|Same service, same model family|
|Business rules validator|`amount > vendor_avg` SQL logic|Your rule is simpler but same concept|
|A2I human review|Not built yet — Month 3 feature|Flag in Obsidian|
|DynamoDB|`flagged_invoices.csv` → eventually PostgreSQL|CSV is your DynamoDB at MVP scale|
|Parameter Store|Hardcoded thresholds in your scripts today|Externalize these in Month 2|

**What to drop entirely**: Cloud9 as IDE (you have Cursor), CDK deployment (you have Docker + AWS CLI), SageMaker workforce (overkill for 500 invoices/day MVP).

**Single most transferable insight**: The **callback token pattern** in Step Functions/A2I is exactly what your LangGraph human-in-the-loop node needs in Month 3. LangGraph's `interrupt()` mechanism is the direct equivalent. You are building toward this pattern already without knowing it.

**MVP at 1/10th scale and budget**: Python script + SQLite pre-filter + Bedrock API call per flagged invoice + JSON output to CSV. That is Day 4-5 of your current roadmap. You are already building the correct MVP.

---
## PHASE 3 — PAIN POINTS, BOTTLENECKS, BUGS
### Pain Points (severity-ranked)

**CRITICAL** — **Hallucinated field values accepted as ground truth** 
Haiku extracts a wrong value. Business rules check only field presence, not value plausibility. Wrong value passes, writes to DynamoDB, corrupts downstream. Inherent to the design as written — fixable by adding value-range validation and confidence scoring.

**CRITICAL** — **No idempotency** 
Same document processed twice = two records, potential duplicate payment. Fixable: hash document content on S3 upload, check DynamoDB for existing hash before starting execution.

**CRITICAL** — **Callback token expiry silently blocks executions** 
A2I reviewer doesn't act within timeout window. Step Functions execution hangs. No alert. No retry. Fixable but requires explicit timeout state and error handling in state machine definition.

**HIGH** — **CORS misconfiguration (`AllowedOrigins: *`)**  
S3 bucket accepts cross-origin requests from any domain. In an AP system handling financial documents, this is an open door. Fixable immediately: restrict to known application domain.

**HIGH** — **No Bedrock output schema enforcement** 
Plain text prompting with no tool use / structured output. Parser will break on edge-case Haiku responses. Quantified risk: in production at 500 invoices/day, you will hit a parsing failure within the first week. Fixable: use Bedrock tool use feature to force typed JSON output.

**HIGH** — **A2I cost cliff at scale** 
At 20% review rate, A2I costs 7× the rest of the pipeline. Not inherent to design — fixable by tuning business rules to reduce false-positive review triggers, or replacing A2I with a cheaper human review mechanism.

**MEDIUM** — **Parameter Store read on every Lambda invocation** 
No caching. Every business rules check calls SSM GetParameter. At 500 invoices/day with 3-page avg, that's 1,500 SSM reads/day. Cost is negligible ($0.05/10k reads) but latency adds ~50ms per invocation unnecessarily. Fixable: cache in Lambda environment variable with TTL.
Bottlenecks

**Theoretical maximum throughput as designed**: Bedrock Haiku has a default quota of ~100 requests per minute in us-east-1. At 3 pages/invoice, that's ~33 invoices/minute maximum, or ~47,000 invoices/day. Your 500/day is well within limits. But: if you share a Bedrock account with other workloads, this quota is shared, and you will hit throttling with no warning.
Biggest single bottleneck at scale: A2I human review queue. Humans process perhaps 20-30 documents/hour. If 20% of 500 invoices/day (100 documents) require human review, and you have one reviewer, backlog accumulates within 3-4 days of operation.
Component whose upgrade gives biggest throughput improvement: Replace A2I with automated re-extraction using a different prompt or higher-capability model (Sonnet instead of Haiku) for failed documents. Eliminates the human bottleneck entirely for most cases.

### Bottlenecks

**Theoretical maximum throughput as designed**: Bedrock Haiku has a default quota of ~100 requests per minute in us-east-1. At 3 pages/invoice, that's ~33 invoices/minute maximum, or ~47,000 invoices/day. Your 500/day is well within limits. ***But***: if you share a Bedrock account with other workloads, this quota is shared, and you will hit throttling with no warning.

**Biggest single bottleneck at scale**: A2I human review queue. Humans process perhaps 20-30 documents/hour. If 20% of 500 invoices/day (100 documents) require human review, and you have one reviewer, backlog accumulates within 3-4 days of operation.

**Component whose upgrade gives biggest throughput improvement**: Replace A2I with automated re-extraction using a different prompt or higher-capability model (Sonnet instead of Haiku) for failed documents. Eliminates the human bottleneck entirely for most cases.

### Probable Bugs (production, not mentioned in blog)

**Bug 1** — **Sharp library architecture mismatch** 
Trigger: Deploy to Lambda on ARM64 (Graviton) architecture after building Sharp for x64. Symptom: Lambda crashes immediately with "invalid ELF header". Silent during CDK deploy, loud only at first invocation. The blog explicitly builds Sharp for x64 Linux — if anyone changes the Lambda architecture, this breaks.

**Bug 2** — **Haiku 5MB image limit exceeded** 
Trigger: High-resolution scan of a dense invoice page exceeds 5MB as a PNG. Symptom: Bedrock returns HTTP 400 error. Lambda exception thrown. Step Functions execution fails. Loud failure, but no retry or downsampling logic stated.

**Bug 3** — **Step Functions Map state concurrency explosion** 
Trigger: A 40-page document is uploaded. Map state spawns 40 concurrent Lambda invocations simultaneously. Each calls Bedrock. 40 simultaneous Bedrock calls per document × multiple concurrent documents = immediate throttling. Symptom: HTTP 429 from Bedrock, Lambda retries with exponential backoff, execution time balloons. Partially loud, partially silent (slow).

**Bug 4** — **DynamoDB write collision on multipage document** 
Trigger: Map state processes pages in parallel. Two Lambdas finish at the same time and both attempt to write their page's extracted data to the same DynamoDB item. Without conditional writes or atomic updates, one write overwrites the other. Symptom: silently lost field data. This is the most insidious bug in the entire pipeline.

**Bug 5** — **Parameter Store `validationrequied` typo is load-bearing** 
Trigger: A developer "fixes" the typo in Parameter Store key name to `validationrequired` without updating the Lambda code that reads it. Lambda reads a non-existent key, gets null, defaults to... what? Not defined. Symptom: either all documents bypass human review (silent) or Lambda throws exception (loud). The blog has a typo in its own parameter name. It is in production code.

**Bug 6** — **A2I task created but document image not accessible** 
Trigger: S3 CORS is later restricted (fixing the security issue above) to specific origins, but A2I labeling portal is not in the allowed origins list. Symptom: reviewer opens A2I UI, document image fails to load, reviewer cannot complete task, callback token never fires, Step Functions execution hangs. Silent at pipeline level, loud only to the confused human reviewer.

---
## PHASE 4 — REMEDIATION TABLE

|Pain Point / Bug|Specific Fix|Trade-off|Cost|Priority|
|:---:|:---:|:---:|:---:|:---:|
|Hallucinated values accepted|Use Bedrock tool use (structured output) to enforce typed JSON schema. Add value-range validation Lambda: invoice amount must be > $0 and < $10M, date must be parseable, vendor ID must exist in reference table|Slightly higher prompt token count (~15%)|1 day engineering|**Fix now**|
|No idempotency|SHA-256 hash of S3 object key + file size on upload. Check DynamoDB GSI for existing hash before starting Step Functions execution. Reject duplicate with 200 OK + "already processed" status|Adds one DynamoDB read per document|0.5 days engineering|**Fix now**|
|Callback token expiry|Add `HeartbeatSeconds` and `TimeoutSeconds` to the A2I Wait state in Step Functions. On timeout, route to a DLQ SQS queue and send SNS alert to ops team|Requires defining acceptable review SLA|0.5 days engineering|**Fix now**|
|CORS `AllowedOrigins: *`|Restrict to your application's specific domain. Add S3 bucket policy blocking public access entirely. Use pre-signed URLs for A2I document access instead of public CORS|A2I UI must be updated to use pre-signed URLs|0.5 days engineering|**Fix now**|
|No Bedrock output schema|Switch all Bedrock calls to tool use / function calling mode. Define invoice extraction schema as a tool definition. Bedrock forces Haiku to return typed JSON.|Tool use increases latency ~10-15%|1 day engineering|**Fix now**|
|A2I cost cliff|Set business rule threshold to trigger A2I only when ≥2 fields are missing (not just 1). Add a second-pass Bedrock call with Sonnet (higher accuracy) before escalating to A2I — catch 60-70% of failures without human.|Adds per-document Sonnet cost (~$0.003) for failed docs|1 day engineering|**Fix at scale**|
|Parameter Store caching|Cache SSM parameter in Lambda /tmp or environment variable. Refresh on cold start + every 5 minutes via TTL check.|Stale config for up to 5 min after update|2 hours|**Fix now**|
|Sharp architecture mismatch|Pin Lambda architecture explicitly in CDK (`Architecture.ARM_64` or `X86_64`). Build Sharp in CI/CD pipeline matching Lambda architecture. Add integration test that invokes splitter Lambda with known PDF.|CI/CD pipeline setup time|0.5 days|**Fix now**|
|5MB image limit|Add image downsampling step after page split: if PNG > 4MB, resize to 150 DPI before Bedrock call. Use Sharp (already in stack) for this.|Slight accuracy reduction on dense documents|3 hours|**Fix now**|
|Map state concurrency explosion|Add `MaxConcurrency: 5` to Step Functions Map state. This limits parallel Bedrock calls to 5 per execution regardless of page count.|Increases processing time for large docs|30 minutes|**Fix now**|
|DynamoDB write collision|Use DynamoDB `UpdateItem` with attribute-level updates instead of `PutItem`. Each page Lambda updates only its own fields using expression attributes.|Slightly more complex Lambda code|2 hours|**Fix now**|
|Parameter Store typo|Rename key to `validation_required` (with underscore, correctly spelled). Update Lambda code. Add unit test that reads the key and asserts non-null.|One-time migration|1 hour|**Fix now**|
|A2I image load failure after CORS fix|Pre-generate S3 pre-signed URLs (1-hour expiry) for document images when creating A2I task. Pass pre-signed URL in A2I task input.|URLs expire — reviewer must complete within 1 hour|2 hours|**Fix now**|

---

## PHASE 5 — THE HARDER QUESTIONS

### Q1 — The Scale Question

This architecture as written breaks at approximately **2,000 documents/day** on a standard AWS account, and the first thing that breaks is **Bedrock Haiku throughput quota**.

<u>First</u>, Default Haiku quota in us-east-1 is approximately 100 RPM (requests per minute) and 100,000 TPM (tokens per minute). At 3 pages/invoice × 700 tokens/page average, 2,000 invoices/day requires ~291 RPM sustained during business hours if processed in a 7-hour window. You hit the RPM wall at roughly 2,000-2,500 invoices/day without quota increases.

<u>Second</u>, thing to break: Step Functions execution history. Each execution stores state transition history. At 10,000 documents/day with 40-page documents, you generate enormous execution history that hits the 25,000 events/execution limit on very large documents, and the 1,000 concurrent execution limit on the account.

<u>Third</u> : A2I human review queue becomes a permanent backlog at scale. There is no architectural solution to this in the current design — it is a human capacity problem that the architecture does not acknowledge.

For your context (500/day): you are completely safe. This architecture would serve you to approximately 4× your current scale with no changes.

### Q2 — The Regulation Question

**GDPR**: S3 bucket stores raw invoice PDFs indefinitely. No retention policy stated, no deletion mechanism, no data subject access request capability. If your invoices contain personal data (vendor contact names, addresses), you are non-compliant from day one. DynamoDB stores extracted data — also no TTL or deletion policy.

**SOX (most relevant to your AP domain)**: No audit trail of who changed what in DynamoDB. A human reviewer can modify extracted data in A2I — that correction is written to DynamoDB, but there is no immutable log of what was changed, by whom, when, and why. SOX requires exactly this for financial data. The current architecture fails a SOX audit.

**HIPAA**: Not applicable to AP invoices unless your vendors are healthcare providers and invoices contain PHI. If so, Bedrock is HIPAA-eligible but requires a BAA with AWS. Not mentioned in the blog.

**Most dangerous compliance gap for your use case (AP)**: The absence of an immutable audit trail for human reviewer changes. In AP, that gap is a SOX finding. Fix: use DynamoDB Streams → Lambda → append-only audit table. Every write to the main table creates an immutable audit record. Engineering cost: 1 day.

### Q3 — The Vendor Question

If AWS deprecated **Amazon A2I** tomorrow (the most likely candidate given its niche adoption): <br>**rebuild time 2-3 weeks**.<br>Replace with a simple web application (FastAPI + React) that presents flagged documents to reviewers, stores corrections in the same DynamoDB table, and uses SQS as the task queue. Callback token pattern replaced by SQS message acknowledgment.

If AWS deprecated **AWS Step Functions**: <br> **rebuild time 3-4 weeks**.<br> Replace with Apache Airflow (managed via MWAA) or — for your stack specifically — LangGraph already handles this. You are building the right replacement without knowing it.

If AWS deprecated **Amazon Bedrock**: <br> **rebuild time 4-6 weeks** for model migration + prompt re-tuning. <br> Replace with OpenAI API (GPT-4o has equivalent vision capabilities) or self-hosted Llama 3 on EC2. The prompt engineering work is largely portable; the infrastructure integration is not.

**Deepest lock-in component**: Bedrock, because your extraction accuracy is model-specific. Every prompt is tuned to Haiku's behavior. Changing models requires re-validating extraction accuracy on your entire document corpus.

### Q4 — The Economics Question

For AP invoice processing at your scale (500 invoices/day):

A junior AP auditor in India costs approximately ₹4-6 lakh/year (~$5,000-7,000 USD). They can process roughly 100-150 invoices/day manually with reasonable accuracy.

This pipeline at 500 invoices/day costs approximately $481/month ($5,772/year) at 20% A2I rate — already approaching the cost of one junior auditor who processes less volume.

**The crossover happens at 20-30% A2I escalation rate** , where the pipeline costs the same as a human doing the same work. Below 10% A2I rate, the pipeline wins decisively (cost ~$100/month vs $7,000/year human). Above 30% A2I rate, the economics deteriorate rapidly because A2I charges $0.14 per object — you are paying human wages through AWS pricing.

**What this tells you about where AI actually adds value**: AI adds value in the pre-filter and extraction layer — not in the review layer. The SQL pre-filter (your amount > vendor_avg query) and structured extraction are where AI earns its cost. The human review loop is a crutch for low-confidence extraction. The real architectural goal is to drive A2I escalation rate below 5% through better extraction, not to build a better A2I workflow. Your current MVP is correctly focused on the pre-filter layer.

### Q5 — The Failure Scenario Question

**Incident Report — AP-IDP-001**

**Date**: Tuesday, a peak month-end processing day. 847 invoices uploaded in a 3-hour window (1.7× normal volume due to month-end vendor billing cycle).

**Time**: 09:14 IST — batch upload begins via S3.

**Trigger**: A large vendor submits a 38-page consolidated invoice PDF. Step Functions starts execution. Map state spawns 38 concurrent Lambda invocations, each calling Bedrock Haiku simultaneously.

**Cascade**:
* 09:14:23 — 38 simultaneous Bedrock calls hit the account's 100 RPM quota, already stressed by the other 846 concurrent documents being processed.
* 09:14:25 — Bedrock returns HTTP 429 (ThrottlingException) on 31 of 38 Lambda invocations.
* 09:14:25 — Lambda retries with exponential backoff. First retry at 2 seconds, second at 4 seconds, etc.
* 09:15:10 — Meanwhile, 200 other documents are also retrying. Bedrock quota is completely saturated.
* 09:18:00 — Lambda functions begin timing out (15-minute max not yet hit, but retry backoff has pushed total duration to 4+ minutes per page).
* 09:22:00 — Step Functions executions begin failing with States.TaskFailed. No DLQ. Failed documents are silently lost.
* 09:22:01 — DynamoDB receives partial writes from the documents that did complete. 12 invoices have only pages 1-2 extracted; pages 3+ are missing. Business rules validator sees partial data, some pass (because the missing fields aren't on pages 1-2), incorrect data writes to DynamoDB.
* 09:45:00 — Ops team notices nothing. No CloudWatch alarm. No SNS alert. No DLQ.
* **14:30:00** — AP manager notices 200+ invoices are missing from DynamoDB during month-end reconciliation. Escalates.

**Detection time**: 5 hours 16 minutes.

**Recovery**:

* Re-upload all failed invoices manually (if the original files are still available — S3 lifecycle policy may have moved them to Glacier).
* Re-process through pipeline.
* Identify and correct the 12 partial-extraction records in DynamoDB — requires manual comparison against original PDFs.
* No rollback mechanism exists.

**Recovery time**: 6-8 hours of engineering time + 2-3 hours of AP team reconciliation.

**Total blast radius**: 200+ invoices unprocessed, 12 invoices with corrupted extracted data in DynamoDB, month-end close delayed, potential missed payment deadlines with vendors.

**Root causes**: No Map state `MaxConcurrency` limit, no Bedrock throttle handling with bounded retry, no DLQ for failed Step Functions executions, no CloudWatch alarm on Bedrock 429 errors, no idempotency to safely re-process without duplication risk.

***All of these are fixable in one engineering sprint. None of them are mentioned in the blog***.

---

## Obsidian Log Entry (copy this tonight)
```
## Architect Autopsy — IDP Blog (Day 4)
**Source**: https://aws.amazon.com/blogs/machine-learning/scalable-intelligent-document-processing-using-amazon-bedrock/
**Autopsy date**: 2026-05-18

**Cost cliff**: A2I at 20% escalation rate = $420/month of $481 total
**Worst silent failure**: Haiku hallucinates invoice amount, passes 
  business rules, corrupts DynamoDB
**Most fragile seam**: Bedrock response → Lambda (no schema contract)
**Deepest lock-in**: Bedrock/Haiku (prompt-tuned, not portable)
**Biggest missing piece**: Idempotency + DLQ + Bedrock output schema

**My stack mapping**:
Step Functions = LangGraph ✓
Bedrock/Haiku = Bedrock (my stack) ✓  
Business rules validator = SQL pre-filter (amount > vendor_avg) ✓
A2I = Month 3 feature, use LangGraph interrupt() pattern
DynamoDB = flagged_invoices.csv today, PostgreSQL at scale

**Pattern stolen**: Saga pattern for human-in-the-loop via callback token
  → LangGraph interrupt() is my implementation

[[idempotency]] [[saga-pattern]] [[bedrock-throttling]] 
[[silent-failure-modes]] [[ap-audit-pipeline]]
```

---

> That is what the autopsy prompt produces when run properly. Save this output alongside the prompt in Obsidian. Every future blog gets this treatment. Your architect muscle is built by repetition of this exact interrogation process, not by reading more blogs.