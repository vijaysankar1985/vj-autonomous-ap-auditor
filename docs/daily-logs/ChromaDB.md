# ChromaDB

# ChromaDB

**Type**: Vector database (local, open-source)
**Used in**: Autonomous AP Auditor — Month 1

## What it does
Stores embedding vectors alongside their source text (documents) and metadata.
Enables similarity search: given a query vector, returns the nearest stored vectors by distance.

## Key concepts
- `PersistentClient(path=...)` — writes index to disk, survives process restarts
- `EphemeralClient()` — in-memory only, dies with the process
- Collection = a named group of vectors (like a table in SQL)
- `hnsw:space: cosine` — must be set at collection creation, cannot be changed later

## Distance metric
Returns `1 - cosine_similarity`. Range: 0.0 (identical) → 1.0 (orthogonal) → 2.0 (opposite).
Good retrieval: correct chunk scores < 0.3, wrong chunks score > 0.6.
Today's scores (0.48–0.63): thin margins due to invoice text homogeneity.

## Production limitation
Local ChromaDB is a dev tool. No replication, no high-concurrency write safety.
Replace with managed vector store (Pinecone, AWS OpenSearch Serverless) in Month 3.

## Related
[[HNSW-index]] | [[cosine-similarity]] | [[RAG-pipeline]]

