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