"""
Day 08: Generate embeddings from invoice chunks using sentence-transformers.
Model: all-MiniLM-L6-v2 (384-dim, local, no API key required)
Input:  chunk_invoice_text.py output (3 chunks)
Output: 3 embedding vectors, cosine similarity matrix, top retrieval result
"""

from sentence_transformers import SentenceTransformer
import numpy as np
import json
import os

#------- Reproducing the chunks-----------------------------------------------------------------------------------------
with open("vj-autonomous-ap-auditor/data/raw/sample_invoice_raw_text.txt", "r", encoding="utf-8") as f:
    raw_text = f.read()

source_file = os.path.basename("vj-autonomous-ap-auditor/data/raw/sample_invoice_raw_text.txt")

# Replicating the chunking logic
chunk_size = 1000
overlap = 100
chunks = []
chunk_metadatas = []   # ← NEW: parallel list, one dict per chunk
start = 0
chunk_index = 0

while start < len(raw_text):
    end = start +chunk_size
    chunk_text = raw_text[start:end]
    chunks.append(chunk_text)

    # Metadata for this chunk — injected at creation time
    chunk_metadatas.append({
        "source": source_file,
        "chunk_index": chunk_index,
        "page_proxy": chunk_index + 1,   # txt has no real pages; index+1 is honest
        "char_start": start,
        "char_end": end,
        "vendor": "UNKNOWN"              # invoice-specific field — placeholder for now
    })

    start += chunk_size - overlap
    chunk_index += 1

print(f"[+] Loaded {len(raw_text)} chars, produced {len(chunks)} chunks")

#--- 2. Load the model and embed --------------------------------------------------------------------------------------
print("[+] Loading sentence-transformers model (downloads once ~90MB)...")
model = SentenceTransformer(model_name_or_path="all-MiniLM-L6-v2")

embeddings = model.encode(chunks, show_progress_bar=True)

print(f"\n[+] Embedding shape: {embeddings.shape}") # Expecting a (3, 384) — 3 chunks, each a 384-dimensional vector

#--- 3. We will inspect one vector--------------------------------------------------------------------------------------
print(f"\n[+] First 10 values of Chunk 0 embedding:")
print(embeddings[0][:10])
print(f"    Vector norm: {np.linalg.norm(embeddings[0]):.4f}")
# Sentence-transformers normalizes by default; norm should be ~1.0

#--- 4. We will cosine similarity--------------------------------------------------------------------------------------
def cosine_similarity(a:list, b:list) -> float:
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

print("\n[+] Cosine similarity between chunks (should show structural overlap):")
for i in range(len(chunks)):
    for j in range(i + 1, len(chunks)):
        sim = cosine_similarity(embeddings[i], embeddings[j])
        print(f"    Chunk {i} ↔ Chunk {j}: {sim:.4f}")

#--- 5. Retrieval Simulation Pay-off --------------------------------------------------------------------------------------
query = "What is the total amount due on this invoice?"
query_embedding = model.encode([query])[0]

cos_similarities = [cosine_similarity(query_embedding, emb) for emb in embeddings]
best_chunk_idx = int(np.argmax(cos_similarities))

print(f"\n[+] Query: '{query}'")
print(f"    Similarity scores: {[f'{s:.4f}' for s in cos_similarities]}")
print(f"    Best chunk: [{best_chunk_idx}]")
print(f"\n--- RETRIEVED CHUNK [{best_chunk_idx}] ---")
print(chunks[best_chunk_idx][:400])  # first 400 chars

#--- 6. Save the Embeddings --------------------------------------------------------------------------------------
# output = {
#     "model":"all-MiniLM-L6-v2",
#     "dimensions":384,
#     "chunk_count":len(chunks),
#     "embeddings": [emb.tolist() for emb in embeddings],
#     "chunk_texts":chunks
# }

output = {
    "model": "all-MiniLM-L6-v2",
    "dimensions": 384,
    "chunk_count": len(chunks),
    "embeddings": [emb.tolist() for emb in embeddings],
    "chunk_texts": chunks,
    "chunk_metadatas": chunk_metadatas    # ← NEW
}

with open ("vj-autonomous-ap-auditor/data/embeddings.json", "w") as f:
    json.dump(output, f)

print(f"\n[+] Saved embeddings → data/embeddings.json")
print("[+] Day 8 complete. Ready for ChromaDB ingestion on Day 9.")