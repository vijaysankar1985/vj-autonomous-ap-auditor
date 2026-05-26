import json
import chromadb
from chromadb.config import Settings

# ──1. Loading embeddings json  ────────────────────────────────
with open ("vj-autonomous-ap-auditor/data/embeddings.json", "r") as f:
    data = json.load(f)

# data is expected to be a list of dicts, each with:
#   "id"        : str  (e.g. "chunk_0")
#   "text"      : str  (the raw chunk text)
#   "embedding" : list[float]  (384 floats)

# ── 2. Init ChromaDB — persistent local store ────────────────────────────────
client = chromadb.PersistentClient(path = "vj-autonomous-ap-auditor/data/chromadb")

# Delete + recreate so re-runs are idempotent (safe to run repeatedly)
try:
    client.delete_collection("invoice_chunks")
except Exception:
    pass

collection = client.create_collection(name ="invoice_chunks", 
                                      metadata={"hnsw:space": "cosine"}
                                      ) # must match your embedding model

# ── 3. Ingest ────────────────────────────────────────────────────────────────
ids = [f"chunk_{i}" for i in range(data["chunk_count"])]
texts      = data["chunk_texts"]
embeddings = data["embeddings"]


# Sanity check before ingesting
assert len(ids) == len(texts) == len(embeddings), "Array length mismatch!"
print(f"Loaded {len(ids)} chunks. First text preview: {texts[0][:80]}")

metadatas = data["chunk_metadatas"]   # ← pull from JSON
collection.add(ids=ids, embeddings= embeddings, documents=texts, metadatas=metadatas)

print(f"✅ Ingested {len(ids)} chunks into 'invoice_chunks' collection.")
print(f"   Collection count: {collection.count()}")