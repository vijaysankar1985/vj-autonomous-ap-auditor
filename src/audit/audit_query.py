'''
audit_query.py

Day 04 - Session B

Purpose: To flag invoices where the amount exceeds the vendor's average.
Output data : data/processed/flagged_invoices.csv

Note for architect:
This is a threshold-based anomaly detection at its simplest. The 'vendor_
average is our baseline. Deviation from baseline = flag. In production grade 
upgrade, we will update average (AVG) with a rolling 90-day median or a 
z- score treshold (>2σ), but the structural pattern is identical.
'''

import sqlite3
import csv
import os
from datetime import datetime

#---------------CONFIG-------------------------------------------------------
DB_PATH = "D:/DS/180 Days AI Architect/vj-autonomous-ap-auditor/data/raw/invoices.db"
OUT_PATH =  "vj-autonomous-ap-auditor/data/processed/flagged_invoices.csv"


def get_connection(db_path:str):
    '''Return a sqlite3 connection with row_factory set to Row.
    
    Row factory lets you access columns by name (row['vendor_name'])
    instead of index (row[2]). Always use this — it makes code
    readable and resilient to column order changes.'''

    if not os.path.exists(db_path):
        raise FileNotFoundError(
            f"Database not found at '{db_path}'."
            "Run the data ingestion script first."
        )
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def fetch_flagged_invoices(conn: sqlite3.Connection)-> list[sqlite3.Row]:
    '''
    Core audit query.
    SQL CTE vendor_stats computes the average amount per vendor.
    Main query joins every invoice back to its vendor's average, 
    then filters WHERE invoice amount exceeds that average.

    Why CTE and why not sub-query?
    - Readable: the baseline computation is named and isolated.
    - Debuggable: you can SELECT * FROM vendor_stats to inspect it.
    - Extensible: add stddev, median , percentiles to vendor_stats later
                  without touching the main filter logic. 
    '''
    query = """
        WITH vendor_stats AS (
            SELECT
                vendor_name,
                AVG(amount)                    AS avg_amount,
                COUNT(*)                       AS invoice_count,
                MAX(amount)                    AS max_amount,
                MIN(amount)                    AS min_amount
            FROM invoices
            GROUP BY vendor_name
        )
        SELECT
            i.invoice_id,
            i.vendor_name,
            i.amount,
            i.invoice_date,
            i.status,
            ROUND(vs.avg_amount, 2)                                          AS vendor_avg,
            ROUND(i.amount - vs.avg_amount, 2)                               AS deviation,
            ROUND((i.amount - vs.avg_amount) / vs.avg_amount * 100, 1)       AS deviation_pct,
            vs.invoice_count                                                 AS vendor_invoice_count
        FROM invoices i
        JOIN vendor_stats vs ON i.vendor_name = vs.vendor_name
        WHERE i.amount > vs.avg_amount
        ORDER BY deviation_pct DESC
    """
    cursor = conn.execute(query)
    return cursor.fetchall()

def export_to_csv(rows:list[sqlite3.Row], out_path:str) -> int:
    '''
    Write flagged rows to CSV.
    Returns the count of rows written (use for logging / validation).

    Note:
    csv.DictWriter is used because sqlite3.Row supports
    keys() — we can extract column names dynamically without
    hardcoding them. This makes the exporter reusable.
    '''
    if not rows:
        print("[WARN] No flagged invoices found. CSV not written.")
        return 0
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    fieldnames = rows[0].keys()

    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows([dict(row) for row in rows])
    
    return len(rows)
def print_summary(rows:list[sqlite3.Row])->None:
    '''
    Console Summary - gives you instant feedback without opening the CSV.
    An architect always knows what their pipeline produced.
    '''
    if not rows:
        return 
    
    print("\n" + "="*60)
    print("  FLAGGED INVOICE AUDIT SUMMARY")
    print(f"  Run timestamp : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    print(f"  Total flagged : {len(rows)} invoices")

    # Top 5 by deviation %
    print("\n  Top 5 by deviation from vendor average:\n")
    print(f"  {'Invoice ID':<15} {'Vendor':<25} {'Amount':>10} {'Vendor Avg':>12} {'Dev %':>8}")
    print(f"  {'-'*15} {'-'*25} {'-'*10} {'-'*12} {'-'*8}")

    for row in rows[:5]:
        print(
             f"  {str(row['invoice_id']):<15} "
            f"{row['vendor_name']:<25} "
            f"{row['amount']:>10,.2f} "
            f"{row['vendor_avg']:>12,.2f} "
            f"{row['deviation_pct']:>7.1f}%"
        )
    print("="*60 + "\n")

def main():
    print(f"[INFO] Connecting to database: {DB_PATH}")

    conn = get_connection(DB_PATH)

    print("[INFO] Running audit query...")
    flagged = fetch_flagged_invoices(conn)

    conn.close()

    print_summary(flagged)

    print(f"[INFO] Exporting to: {OUT_PATH}")
    count = export_to_csv(flagged, OUT_PATH)

    if count:
        print(f"[DONE] {count} flagged invoices written to {OUT_PATH}")
    else:
        print("[DONE] No output written — check your data.")


if __name__ == "__main__":
    main()

