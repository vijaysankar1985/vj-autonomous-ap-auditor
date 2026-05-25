# from langchain_chroma import Chroma   # pyright: ignore[reportMissingImports]
# from langchain_huggingface import HuggingFaceEmbeddings # pyright: ignore[reportMissingImports]
# from langchain_community.vectorstores import Chroma # pyright: ignore[reportMissingImports]
# from langchain_community.embeddings import SentenceTransformerEmbeddings # pyright: ignore[reportMissingImports]
# from langchain_core.prompts import ChatPromptTemplate # pyright: ignore[reportMissingImports]
# from langchain_core.output_parsers import StrOutputParser # pyright: ignore[reportMissingImports]
# from langchain_core.runnables import RunnablePassthrough # pyright: ignore[reportMissingImports]
# from langchain_community.llms import Ollama # pyright: ignore[reportMissingImports]


from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
# from langchain_community.llms import Ollama
from langchain_ollama import OllamaLLM
import os
# Absolute path anchored to this script's location
# script is at: vj-autonomous-ap-auditor/data/scripts/query_langchain.py
# __file__ resolves to that path regardless of where you run from
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))        # .../data/scripts
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))    # .../vj-autonomous-ap-auditor
CHROMA_PATH = os.path.join(PROJECT_ROOT, "data", "chromadb")   # .../data/chromadb

print("CHROMA_PATH resolved to:", CHROMA_PATH)



# 1. Load the same embedding model you used during ingest
# embedding_function = HuggingFaceEmbeddings( model_name="sentence-transformers/all-MiniLM-L6-v2")
# embedding_fn = SentenceTransformerEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
# NEW — replace with this
# embedding_fn = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# Must match ingest_chromadb.py exactly — full HuggingFace path
embedding_fn = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# 2. Load from EXISTING collection — do NOT create new
# vectorstore = Chroma(
#     collection_name="invoice_chunks",          # must match ingest_chromadb.py exactly
#     embedding_function=embedding_fn,
#     persist_directory="data/chromadb",         # must match ingest_chromadb.py exactly
#     collection_metadata={"hnsw:space": "cosine"}
# )
vectorstore = Chroma(collection_name="invoice_chunks",
                     persist_directory=CHROMA_PATH, 
                     embedding_function=embedding_fn)



print("Collection count:", vectorstore._collection.count())
print("Persist directory:", vectorstore._client._system.settings.persist_directory)

# Day 12 -
def inspect_retrieved_docs(query: str, retriever, verbose: bool = True) -> dict:
    """
    Diagnostic function: retrieve docs for a query and inspect contents.
    Returns structured report dict — not just docs — so caller can log or assert on it.
    This is the foundation of your RAGAS evaluation pipeline in Month 2.
    """

    # Step 1: retrieve — .invoke() is correct (non-deprecated)
    docs = retriever.invoke(query)

    report = {
        "query": query,
        "num_chunks_retrieved": len(docs),
        "chunks": []
    }

    # Step 2-5: inspect each chunk
    for i, doc in enumerate(docs):

        # Naive relevance: does any query word appear in the chunk text?
        # This is NOT semantic relevance — it's a surface-level sanity check only
        query_words = [w.lower() for w in query.split() if len(w) > 3]  # skip stop words like "is", "the"
        relevance = any(word in doc.page_content.lower() for word in query_words)

        chunk_report = {
            "chunk_index": i + 1,
            "page_content_preview": doc.page_content[:300],
            "full_metadata": doc.metadata,
            "naive_relevance": relevance,
            "char_length": len(doc.page_content)
        }

        report["chunks"].append(chunk_report)

        if verbose:
            print(f"\n{'='*50}")
            print(f"CHUNK {i + 1} of {len(docs)}")
            print(f"{'='*50}")
            print(f"Content preview:\n{doc.page_content[:300]}")
            print(f"\nMetadata: {doc.metadata}")
            print(f"Char length: {len(doc.page_content)}")
            print(f"Naive relevance match: {relevance}")

    # Summary
    matched = sum(1 for c in report["chunks"] if c["naive_relevance"])
    sources = list({c["full_metadata"].get("source", "unknown") for c in report["chunks"]})

    report["naive_match_count"] = matched
    report["sources_hit"] = sources

    if verbose:
        print(f"\n{'='*50}")
        print(f"RETRIEVAL SUMMARY")
        print(f"Query: '{query}'")
        print(f"Chunks retrieved: {len(docs)}")
        print(f"Naive keyword matches: {matched}/{len(docs)}")
        print(f"Source files hit: {sources}")

    return report  # caller gets structured data, not just side effects


# New 3. Prompt template
# {context} = retrieved chunks joined as text
# {question} = the user's question passed through unchanged

prompt = ChatPromptTemplate.from_template("""
You are an AP Auditor assitant. Use only the following context to answer the question. If the answer is not in the context, say you don't know. Do not make up an answer."

Context:
{context}

Question:
{question}""")

#New Step 4: LLM — Ollama runs Mistral locally on your machine
# In Month 2 this line changes to AWS Bedrock — nothing else changes
# llm = Ollama(model="mistral")
# llm = OllamaLLM(model="tinyllama")

#New Step 5: LCEL chain — read this like a Unix pipe
# "context" key: retriever fetches Documents, format_docs joins them to string
# "question" key: RunnablePassthrough sends the question through unchanged
# | prompt : slots both into the template
# | llm : LLM reads the filled prompt and generates an answer
# | StrOutputParser() : converts LLM output object to plain string

# 3. Wire the retriever
retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

# Day 12 diagnostic — run once to inspect what retrieval actually returns
report = inspect_retrieved_docs(
    query="what is the total invoice amount",
    retriever=retriever,
    verbose=True
)

def format_docs(docs):
    return "\n\n".join([d.page_content for d in docs])

# chain = (
#     {"context": retriever | format_docs, "question": RunnablePassthrough()}
#     | prompt
#     | llm
#     | StrOutputParser()
# )

#New Step 6: Run your three test questions
test_questions = [
    "What is the total invoice amount?",
    "Which vendor issued the invoice?",
    "What is the payment due date?",
]

# for question in test_questions:
#     print(f"\nQ: {question}")
#     answer = chain.invoke(question)
#     print(f"A: {answer}")



# # 4. Run the same 3 test questions from Day 9
# test_questions = [
#     "What is the total invoice amount?",
#     "Which vendor issued the invoice?",
#     "What is the payment due date?",
# ]

# for q in test_questions:
#     results = retriever.invoke(q)
#     print(f"\nQ: {q}")
#     print(f"Retrieved: {results[0].page_content[:200]}")
#     print(f"Metadata: {results[0].metadata}")