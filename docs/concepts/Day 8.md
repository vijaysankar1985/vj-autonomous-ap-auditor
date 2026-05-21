# Today's concept learnt

---

## Knowledge - when to select different APIs?

|Option|Cost|Setup friction|Quality for AP text|Credit card needed?|
|:---:|:---:|:---:|:---:|:---:|
|OpenAI `text-embedding-3-small`|minimum OpenAI top-up is $5 (~₹415)| Normal| Good option| Yes (***hence ignoring as of now***)|
|**Google Gemini API** (`text-embedding-004`)|Free tier generous|Medium|Good|No — Google Pay / UPI works|
|`sentence-transformers` (local)|Free forever|Low — pure pip|Excellent for domain text|No (***currently considering to use this now!***)|
|`nomic-embed-text` via Ollama|Free forever|Medium|Good|No|
|Cohere Embed|Free trial|Medium|Good|No|

### Pros and Cons of selecting `sentence-transformers` over OpenAI (as of now)?

- I see the actual vector as a numpy array — no API JSON wrapper obscuring what a 384-dimensional float array looks like.
- Zero cost, zero API key, zero rate limits — I can run it 1,000 times in 45 minutes if I want.
- The concept I need to lock today is *what an embedding is and how it relates to chunks?* — not API authentication plumbing.
- When I switch to Bedrock in Month 3, the local model behavior maps cleanly to `amazon.titan-embed-text-v2` — same interface pattern.

---

## Embeddings

### `text-embedding-3-small` vs `BGE-M3`

|Parameters for Comparison|`text-embedding-3-small`|`BGE-M3`|
|:---:|:---:|:---:|
|From |**OpenAI**|**BAAI**,(Beijing Academy of AI)|
|Vector Dimenstions|Produces 1,536-dimensional vectors (can be truncated to 256 or 512 via API)|Produces up to 8,192-dimensional vectors; supports multi-vector retrieval (dense + sparse + colBERT simultaneously)|
|Multi-lingual support ?| Trained on a massive general-purpose corpus. Strong across English, decent across multilingual|Genuinely multilingual — designed for cross-lingual retrieval|
|How to run ?| Cost: ~$0.02 per million tokens. For AP use, negligible|Runs locally. Open weights. ~570MB model|
|Benchmark: **MTEB** (*Massive Text Embedding Benchmark*) average|~62-63% | ~65-67% |
|Practicality|Black box — I cannot run it locally, I cannot audit its weights|For AP invoices with mixed English/vendor-language content and BGE-M3's multilingual capacity is architecturally significant.

**So , why do I choose `all-MiniLM-L6-v2` today ?**
- Starting to use something local and fast to learn the mechanics.
- Easy to migrate, when I plan to move to AWS Bedrock, use `amazon.titan-embed-text-v2` (AWS-native, no egress charges).
- 384 dimensions, and it is tiny and fast.
- Good enough for English AP text retrieval learning.
- Not production-grade, but exactly right for learning the pipeline.

---
