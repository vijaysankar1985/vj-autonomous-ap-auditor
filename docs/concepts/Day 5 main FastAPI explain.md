# `main.py` broken down line by line, and explained in plain English.

## The Big Picture First

FastAPI is a Python library that lets you create URLs that return data. Instead of running a script manually, you create a web address — and anyone (or any system) that hits that address gets the data back as JSON.

---
## Block 1 — Imports

```python
import csv
import os
from fastapi import FastAPI, HTTPException
```
- `csv` — Python's built-in tool to read .csv files
- `os` — lets you work with file paths and check if files exist
- `FastAPI` — the framework itself
- `HTTPException` — lets you return proper error responses (like 404) when something goes wrong

---

## Block 2 — Create the App

```python
app = FastAPI(
    title="Autonomous AP Invoice Auditor",
    description="Serves flagged invoices for human review",
    version="0.1.0"
)
```
`app` is your application object. Think of it as the server itself. The title, description, version show up automatically in the Swagger UI at /`docs`. One line creates the entire server.

---

## Block 3 — File Path

```python
FLAGGED_CSV_PATH = os.path.join("data", "processed", "flagged_invoices.csv")
```
This builds the path to your CSV in an OS-safe way. `os.path.join` works on both Windows (`data\processed\flagged_invoices.csv`) and Linux (`data/processed/flagged_invoices.csv`) without you worrying about slashes.

---

## Block 4 — The CSV Reader Function

```python
def load_flagged_invoices() -> list[dict]:
    if not os.path.exists(FLAGGED_CSV_PATH):
        raise FileNotFoundError(f"CSV not found at {FLAGGED_CSV_PATH}")
    
    invoices = []
    with open(FLAGGED_CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            invoices.append({...})
    return invoices
```

This is a plain Python function — nothing FastAPI-specific yet.

- `-> list[dict]` — type hint saying "this function returns a list of dictionaries"
- `os.path.exists` — checks if the CSV file is actually there before trying to open it
- `csv.DictReader` — reads each row as a dictionary where **column headers become keys**. So a row becomes `{"invoice_id": "INV-005", "amount": "28000.0", ...}`
- `float(row["amount"])` — CSV stores everything as strings. This converts amount to an actual number
- The function collects all rows into a list and returns it

---

## Block 5 — Root Endpoint
```python
@app.get("/")
def root():
    return {"service": "AP Invoice Auditor", "status": "running"}
```
`@app.get("/")` is a decorator — it tells FastAPI: "when someone visits `http://localhost:8000/`, run the function below and return whatever it returns as JSON."
This is just a health check. Hit `/` → get confirmation the server is alive.

---

## Block 6 — Main Endpoint
```python
@app.get("/flagged-invoices")
def get_flagged_invoices():
    try:
        invoices = load_flagged_invoices()
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    
    return {
        "count": len(invoices),
        "flagged_invoices": invoices
    }
```
- `@app.get("/flagged-invoices")` — when someone hits this URL, run this function
- Calls `load_flagged_invoices()` to get the data
- If CSV is missing → `HTTPException(status_code=404)` → caller gets a proper HTTP 404 error, not a Python crash
If CSV exists → returns a JSON object with a count and the list of invoices

FastAPI **automatically converts()** the Python dictionary you return into JSON. You don't write `json.dumps()` anywhere.

---

## Block 7 — Single Invoice Endpoint
```python
@app.get("/flagged-invoices/{invoice_id}")
def get_single_invoice(invoice_id: str):
```
`{invoice_id}` is a path parameter — it's dynamic. If you visit `/flagged-invoices/INV-005`, FastAPI captures `INV-005` and passes it into the function as `invoice_id`.
Then:
```python
match = [inv for inv in invoices if inv["invoice_id"] == invoice_id]
if not match:
    raise HTTPException(status_code=404, ...)
return match[0]
```
Filters the full list for the one matching invoice. If not found → 404. If found → returns just that one record.

---

## The Mental Model
```
Browser / API caller
        ↓
   HTTP Request (GET /flagged-invoices)
        ↓
   FastAPI routes it to get_flagged_invoices()
        ↓
   Function reads CSV, builds list of dicts
        ↓
   FastAPI converts dict → JSON automatically
        ↓
   HTTP Response back to caller
```
Your `audit_query.py` was a script — you ran it, it did its job, it stopped. `main.py` is a **long-running process** that waits for requests and responds to them. That's the architectural difference between a script and a service.

---
