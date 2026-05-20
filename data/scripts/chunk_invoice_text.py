# scripts/chunk_invoice_text.py
# Day 07 - Chunking Strategy: 1000-char chunks, 100-char overlap
# Concept: overlap ensures a sentence split across a boundary doesn't lose context on either side.

import os

#------------CONFIG------------------------------------------
INPUT_FILE ="vj-autonomous-ap-auditor/data/raw/sample_invoice_raw_text.txt"
CHUNK_SIZE = 1000 # Denotes no.of.characters per chunk.
OVERLAP = 100 # Denotes no.of.characters repeated at the start of the chunk.
# TARGET_KEYWORDS =["NET", "*** TOTAL ( USD ) ***"]
TARGET_KEYWORDS = ["sub total", "total", "balance", "usd $37.50", "promotional code"]
# Note that, TARGET_KEYWORDS list items are case-insensitive, add your actual keyword
#-------------------------------------------------------------

def load_text(file_path:str) -> str:
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Input file not found at the path `{file_path}`")
    with open(file_path, "r", encoding="utf=8") as f:
        return f.read()
    
def chunk_text(text : str, chunk_size : int, overlap : int) -> list[dict]:
    chunks = []
    start = 0
    chunk_index = 0

    while start < len(text):
        end =  start + chunk_size
        chunk_content = text[start : end]
        chunks.append(
            {
                "index":chunk_index,
                "start_char":start,
                "end_char":min(end, len(text)),
                "content":chunk_content
            }
        )
        chunk_index += 1
        start += chunk_size - overlap
    return chunks

def find_target_chunks (chunks : list[dict], keywords = list[str]) -> list[int]:
    '''Return the indices of the chunks containing any of the target keywords.'''
    hits =[]
    for chunk in chunks:
        for kw in keywords:
            if kw in chunk["content"].lower():
                hits.append(chunk["index"])
                break # do not double-count same chunk for multiple keywords
    return hits

def main():
    print("="*60)
    print("CHUNK INVOICE TEXT - Day 07")
    print("="*60)

    # 1. Loading the input file
    raw_text = load_text(INPUT_FILE)
    print(f"\n [INFO] Loaded Text: {len(raw_text)} characters from the '{INPUT_FILE}' ")

    # 2. Chunking
    chunks = chunk_text(text = raw_text, chunk_size=CHUNK_SIZE, overlap=OVERLAP)
    print(f"[INFO] Total chunks created: '{len(chunks)}'")
    print(f"[INFO] Chunk size: '{CHUNK_SIZE}' chars | Overlap : '{OVERLAP}' chars\n")

    # 3. Print all chunks with boundaries
    for chunk in chunks:
        print(f"--- Chunks {chunk['index']} [chars{chunk['start_char']}–{chunk['end_char']}]---")
        print(chunk["content"])
        print()

    # 4. Find target key words chunks
    hits = find_target_chunks(chunks=chunks, keywords=TARGET_KEYWORDS)
    print("=" * 60)
    if hits:
        print(f"[RESULT] 'Total Due' / 'Amount Due' found in chunk(s): {hits}")
        for idx in hits:
            print(f"\n>>> Chunk {idx} content (the one that matters for RAG retrieval):")
            print(chunks[idx]["content"])
    else:
        print("[RESULT] WARNING: Target keywords not found in any chunk.")
        print("         Check spelling in your PDF or adjust TARGET_KEYWORDS list.")
    print("=" * 60)

if __name__ == "__main__":
    main()