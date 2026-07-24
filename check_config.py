import sqlite3, json

db = sqlite3.connect(r'C:\Users\suandetian\.cc-switch\cc-switch.db')

# Check full settings of existing providers
for row in db.execute("SELECT id, app_type, settings_config FROM providers WHERE app_type = 'codex' OR id LIKE '%wiselink%'").fetchall():
    print(f"\n=== Provider: {row[0]} ({row[1]}) ===")
    try:
        cfg = json.loads(row[2])
        print(json.dumps(cfg, indent=2, ensure_ascii=False)[:1500])
    except:
        print(row[2][:500])

# Also check provider_endpoints
print("\n=== Provider Endpoints ===")
for row in db.execute("SELECT * FROM provider_endpoints").fetchall():
    print(row)

db.close()
