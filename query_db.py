import sqlite3, json

db = sqlite3.connect(r'C:\Users\suandetian\.cc-switch\cc-switch.db')
tables = db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
print('Tables:', [t[0] for t in tables])

for t in tables:
    name = t[0]
    print(f'\n=== {name} ===')
    cols = db.execute(f'PRAGMA table_info({name})').fetchall()
    print('Columns:', [(c[1], c[2]) for c in cols])
    rows = db.execute(f'SELECT * FROM {name} LIMIT 10').fetchall()
    for r in rows:
        print(r)

db.close()
