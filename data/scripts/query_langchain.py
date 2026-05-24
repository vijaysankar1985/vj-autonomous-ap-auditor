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


# 1. Load the same embedding model you used during ingest
# embedding_function = HuggingFaceEmbeddings( model_name="sentence-transformers/all-MiniLM-L6-v2")
# embedding_fn = SentenceTransformerEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
# NEW — replace with this
embedding_fn = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# 2. Load from EXISTING collection — do NOT create new
# vectorstore = Chroma(
#     collection_name="invoice_chunks",          # must match ingest_chromadb.py exactly
#     embedding_function=embedding_fn,
#     persist_directory="data/chromadb",         # must match ingest_chromadb.py exactly
#     collection_metadata={"hnsw:space": "cosine"}
# )
vectorstore = Chroma(persist_directory="data/chromadb", embedding_function=embedding_fn)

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
llm = OllamaLLM(model="tinyllama")

#New Step 5: LCEL chain — read this like a Unix pipe
# "context" key: retriever fetches Documents, format_docs joins them to string
# "question" key: RunnablePassthrough sends the question through unchanged
# | prompt : slots both into the template
# | llm : LLM reads the filled prompt and generates an answer
# | StrOutputParser() : converts LLM output object to plain string

# 3. Wire the retriever
retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

def format_docs(docs):
    return "\n\n".join([d.page_content for d in docs])

chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)

#New Step 6: Run your three test questions
test_questions = [
    "What is the total invoice amount?",
    "Which vendor issued the invoice?",
    "What is the payment due date?",
]

for question in test_questions:
    print(f"\nQ: {question}")
    answer = chain.invoke(question)
    print(f"A: {answer}")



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