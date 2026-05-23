from langchain_chroma import Chroma  # pyright: ignore[reportMissingImports]
from langchain_huggingface import HuggingFaceEmbeddings # pyright: ignore[reportMissingImports]

# 1. Load the same embedding model you used during ingest
embedding_function = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# 2. Load from EXISTING collection — do NOT create new
vectorstore = Chroma(
    collection_name="invoice_chunks",          # must match ingest_chromadb.py exactly
    embedding_function=embedding_function,
    persist_directory="data/chromadb",         # must match ingest_chromadb.py exactly
    collection_metadata={"hnsw:space": "cosine"}
)

# 3. Wire the retriever
retriever = vectorstore.as_retriever(search_kwargs={"k": 1})

# 4. Run the same 3 test questions from Day 9
test_questions = [
    "What is the total invoice amount?",
    "Which vendor issued the invoice?",
    "What is the payment due date?",
]

for q in test_questions:
    results = retriever.invoke(q)
    print(f"\nQ: {q}")
    print(f"Retrieved: {results[0].page_content[:200]}")
    print(f"Metadata: {results[0].metadata}")