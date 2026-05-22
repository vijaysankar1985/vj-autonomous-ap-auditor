# cosine-similarity

# Cosine Similarity

## What it measures
The angle between two vectors in high-dimensional space.
Ignores magnitude — only direction matters.

## Formula
cosine_similarity(A, B) = (A · B) / (||A|| × ||B||)

Range: -1 (opposite) → 0 (orthogonal) → 1 (identical direction)

## Why it works for embeddings
Embedding models like all-MiniLM-L6-v2 produce unit-normalized vectors (magnitude = 1).
For unit vectors: cosine similarity = dot product. Simple and fast.

## ChromaDB convention
ChromaDB stores `1 - cosine_similarity` as the distance.
So: 0.0 = perfect match, 1.0 = unrelated, 2.0 = opposite.

## Critical rule
The query vector and stored vectors MUST come from the same embedding model.
Mixing models produces distances that are numerically valid but semantically meaningless.
No error is thrown. Retrieval silently fails.

## Related
[[ChromaDB]] | [[HNSW-index]] | [[all-MiniLM-L6-v2]]

