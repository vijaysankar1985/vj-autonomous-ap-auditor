# HNSW-index

# HNSW Index

**Full name**: Hierarchical Navigable Small World
**Type**: Approximate Nearest Neighbor (ANN) algorithm

## What it does
Builds a multi-layer graph where each node is a vector.
Search navigates the graph layer by layer — fast approximate lookup instead of brute-force comparison.

## Why "approximate"
Does not guarantee finding the mathematically closest vector every time.
Trades a small accuracy loss for massive speed gain at scale.
At 3 chunks (today's project): exact and approximate are identical — scale doesn't matter yet.

## ChromaDB specifics
HNSW index lives in memory during reads.
Persisted to disk on writes via WAL (write-ahead log).
Crash mid-write: WAL makes it recoverable, but not guaranteed under high concurrency.

## When it matters
At 10,000+ chunks, brute-force cosine search becomes too slow.
HNSW makes retrieval sub-linear. This is why vector databases exist.

## Related
[[ChromaDB]] | [[cosine-similarity]]

