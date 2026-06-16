'''
import chromadb
from sentence_transformers import SentenceTransformer

# ── 1. Connect to existing ChromaDB store ───────────────────────────────────
client = chromadb.PersistentClient(path="vj-autonomous-ap-auditor/data/chromadb")
collection = client.get_collection("invoice_chunks")

# ── 2. Load the SAME embedding model you used at ingest time ─────────────────
model = SentenceTransformer(model_name_or_path="all-MiniLM-L6-v2")

def query(question: str, n_results: int=1) -> str:
    q_embedding = model.encode(question).tolist()
    results = collection.query(query_embeddings=[q_embedding],
                               n_results=n_results,
                               include=["documents", "distances", "metadatas"])
    return results

# ── 3. Run 3 test questions ──────────────────────────────────────────────────
test_questions = [
    "What is the total amount due on this invoice?",
    "Who is the vendor on this invoice?",
    "What is the invoice date or due date?",
]

print("\n── RETRIEVAL TEST ──────────────────────────────────────────────────────")
for q in test_questions:
    result = query(q)
    doc = result["documents"][0][0]
    dist = result["distances"][0][0]
    print(f"\nQ: {q}")
    print(f"   Distance : {dist:.4f}  (lower = more similar for cosine)")
    print(f"   Retrieved: {doc[:200]}...")

meta = result["metadatas"][0][0]
print(f"   Metadata : {meta}")
'''
# query_chromadb.py — Day 14: metadata-filtered retrieval
# ChromaDB 1.5.9 workaround: where filter broken for single-source collections
# Solution: retrieve all, filter in Python

import chromadb
from sentence_transformers import SentenceTransformer

# ── 1. Load embedding model ───────────────────────────────────────────────────
embedder = SentenceTransformer("all-MiniLM-L6-v2")

# ── 2. Connect ────────────────────────────────────────────────────────────────
client = chromadb.PersistentClient(path="./data/chromadb")
collection = client.get_collection("invoice_chunks")


# ── 3. Filtered retrieval — Python-side filter (ChromaDB 1.5.9 workaround) ───
def search_by_source(query_text: str, source_file: str, n_results: int = 5):
    query_embedding = embedder.encode(query_text).tolist()

    # Retrieve all chunks — filter applied in Python
    all_results = collection.query(
        query_embeddings=[query_embedding],
        # n_results=collection.count(),
        n_results=30,
        include=["documents", "metadatas", "distances"]
    )

    docs  = all_results["documents"][0]
    metas = all_results["metadatas"][0]
    dists = all_results["distances"][0]

    # Filter by source, preserve similarity ranking
    filtered = [
        (doc, meta, dist)
        for doc, meta, dist in zip(docs, metas, dists)
        if meta.get("source") == source_file
    ]

    # Cap at n_results
    filtered = filtered[:n_results]

    return {
        "documents": [[f[0] for f in filtered]],
        "metadatas": [[f[1] for f in filtered]],
        "distances": [[f[2] for f in filtered]]
    }


# ── 4. Unfiltered retrieval ───────────────────────────────────────────────────
def search_all(query_text: str, n_results: int = 5):
    query_embedding = embedder.encode(query_text).tolist()
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        include=["documents", "metadatas", "distances"]
    )
    return results


# ── 5. Display ────────────────────────────────────────────────────────────────
def display_results(results: dict, label: str = "Results"):
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    print(f"\n{'='*50}")
    print(f" {label}")
    print(f"{'='*50}")

    if not documents:
        print("  No results found.")
        return

    for i, (doc, meta, dist) in enumerate(zip(documents, metadatas, distances)):
        print(f"\n--- Result {i+1} ---")
        print(f"Source     : {meta.get('source', 'N/A')}")
        print(f"Chunk index: {meta.get('chunk_index', 'N/A')}")
        print(f"Page proxy : {meta.get('page_proxy', 'N/A')}")
        print(f"Vendor     : {meta.get('vendor', 'N/A')}")
        print(f"Distance   : {dist:.4f}")
        print(f"Text       : {doc[:300]}...")


# ── 6. Run ────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    query  = "TOTAL TTC"
    source = "sample_invoice_raw_text.txt"

    filtered = search_by_source(query, source)
    display_results(filtered, label=f"Filtered: {source}")

    unfiltered = search_all(query)
    display_results(unfiltered, label="Unfiltered: all documents")