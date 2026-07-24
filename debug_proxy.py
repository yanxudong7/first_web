import sqlite3, json

db = sqlite3.connect(r'C:\Users\suandetian\.cc-switch\cc-switch.db')

# Check proxy backup
print("=== proxy_live_backup ===")
for row in db.execute("SELECT * FROM proxy_live_backup").fetchall():
    print(f"app_type: {row[0]}")
    try:
        cfg = json.loads(row[1])
        print(json.dumps(cfg, indent=2)[:1000])
    except:
        print(str(row[1])[:500])

# Check current codex config being applied
print("\n=== Current Codex config from settings ===")
row = db.execute("SELECT value FROM settings WHERE key = 'common_config_codex'").fetchone()
if row:
    print(row[0][:2000])

db.close()
