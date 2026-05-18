import sqlite3

conn = sqlite3.connect('data/raw/invoices.db')

tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()

print('Tables found:', tables)

for (name,) in tables:
    print(f'\n--- {name} ---')
    cols = conn.execute(f'PRAGMA table_info({name})').fetchall()
    for c in cols:
        print(f'  {c[1]} ({c[2]})')
    count = conn.execute(f'SELECT COUNT(*) FROM {name}').fetchone()[0]
    print(f'  Row count: {count}')

conn.close()