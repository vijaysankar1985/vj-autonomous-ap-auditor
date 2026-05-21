# Day 8 Output Decoded (for future reference)

The output, when I ran the `scripts\generate_embeddings.py` was something similar to:

```text
[+] Loaded 2579 chars, produced 3 chunks
[+] Loading sentence-transformers model (downloads once ~90MB)...
modules.json: 100%|████████████████████████████████████████████████| 349/349 [00:00<?, ?B/s]
D:\DS\180 Days AI Architect\.aiarchitect\Lib\site-packages\huggingface_hub\file_download.py:138: UserWarning: `huggingface_hub` cache-system uses symlinks by default to efficiently store duplicated files but Ir machine does not support them in C:\Users\vijay\.cache\huggingface\hub\models--sentence-transformers--all-MiniLM-L6-v2. Caching files will still work but in a degraded version that might require more space on Ir disk. This warning can be disabled by setting the `HF_HUB_DISABLE_SYMLINKS_WARNING` environment variable. For more details, see https://huggingface.co/docs/huggingface_hub/how-to-cache#limitations.
To support symlinks on Windows, I either need to activate Developer Mode or to run Python as an administrator. In order to activate developer mode, see this article: https://docs.microsoft.com/en-us/windows/apps/get-started/enable-Ir-device-for-development
  warnings.warn(message)
Warning: I are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
config_sentence_transformers.json: 100%|███████████████████████████| 116/116 [00:00<?, ?B/s]
README.md: 10.5kB [00:00, ?B/s]
sentence_bert_config.json: 100%|█████████████████████████████████| 53.0/53.0 [00:00<?, ?B/s]
config.json: 100%|██████████████████████████████████████████| 612/612 [00:00<00:00, 610kB/s]
model.safetensors: 100%|███████████████████████████████| 90.9M/90.9M [00:04<00:00, 20.8MB/s]
Loading weights: 100%|██████████████████████████████████| 103/103 [00:00<00:00, 7020.61it/s]
tokenizer_config.json: 100%|███████████████████████████████████████| 350/350 [00:00<?, ?B/s]
vocab.txt: 232kB [00:00, 12.6MB/s]
tokenizer.json: 466kB [00:00, 29.3MB/s]
special_tokens_map.json: 100%|█████████████████████████████████████| 112/112 [00:00<?, ?B/s]
config.json: 100%|█████████████████████████████████████████████████| 190/190 [00:00<?, ?B/s]
Batches: 100%|████████████████████████████████████████████████| 1/1 [00:00<00:00,  3.86it/s]

[+] Embedding shape: (3, 384)

[+] First 10 values of Chunk 0 embedding:
[-0.062516    0.01771433 -0.0166459  -0.00850157 -0.04759337 -0.01658214
 -0.04112373  0.0159195   0.04691378  0.01147231]
    Vector norm: 1.0000

[+] Cosine similarity between chunks (should show structural overlap):
    Chunk 0 ↔ Chunk 1: 0.9159
    Chunk 0 ↔ Chunk 2: 0.9300
    Chunk 1 ↔ Chunk 2: 0.9324

[+] Query: 'What is the total amount due on this invoice?'
    Similarity scores: ['0.5198', '0.4338', '0.5069']
    Best chunk: [0]

--- RETRIEVED CHUNK [0] ---
--- Page 1 ---
 Invoice #13594027
Description
Total
Sub Total
Credit
USD $0.00
Total
Transactions
Transaction Date
Transaction ID
Amount
Balance
PDF Generated on 06/23/2018
Powered by TCPDF (www.tcpdf.org)
1 Main St.
Bevery Hills, CA 90210
Phone: +1 (800) 555-5555
email@Irdomain.com
 
 
  
  
 
USD $50.00
 
  
  
 
  
Promotional Code: 25OFF - 25.00% Recurring Discount
USD $37.50
USD $37.50
USD 

[+] Saved embeddings → data/embeddings.json
```
---

## What do I infer from the output?

- Check 1 — Shape: (3, 384) ✅ Exactly right. 3 chunks, 384 dimensions each.
- Check 2 — Norm: 1.0000 ✅ Perfect normalization. Cosine similarity will work correctly on these vectors.
- Check 3 — Similarity pattern: This is where it gets interesting.

```text
Chunk 0 ↔ Chunk 1: 0.9159
Chunk 0 ↔ Chunk 2: 0.9300  ← should be lowest, but isn't
Chunk 1 ↔ Chunk 2: 0.9324
```
- The expected pattern was adjacent chunks more similar than non-adjacent.
- That's not what I got — Chunk 0↔2 is higher than Chunk 0↔1. 
    - This is not a bug. 
    - It's a domain signal worth understanding: My invoice text is so short and repetitive (the same vendor boilerplate, currency strings, and structural labels repeat across all pages) that all three chunks are semantically near-identical to the model. 
    - The similarity scores are all above 0.91 — these aren't meaningfully differentiated documents, they're variations of the same financial template. 
    - This is exactly ***the kind of retrieval failure mode*** I need to know exists.
- Check 4 — Retrieval: Best chunk: [0], similarity 0.5198 ✅ Correct chunk retrieved. 
    - But by noticing  the margin: 0.5198 vs 0.5069. That's razor-thin. 
    - The model barely preferred Chunk 0. 
    - This is because "total amount due" appears fragmented across the PyMuPDF text extraction. 
    - I can see it in the retrieved text: `Total`, `Sub Total`, `USD $37.50` are scattered, not in a clean sentence. 

---

## My final vedict

- The embedding is working; the underlying extraction is still the real problem .

---