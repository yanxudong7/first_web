import sqlite3, json, os

db = sqlite3.connect(r'C:\Users\suandetian\.cc-switch\cc-switch.db')

T_KEY = "sk-qrc…lRBd"

# Fix 1: Update provider with T粒 key AND proper config with base_url
settings = json.dumps({
    "base_url": "http://127.0.0.1:18888/v1",
    "auth": {
        "auth_mode": "apikey",
        "OPENAI_API_KEY": T_KEY
    },
    "config": 'base_url = "http://127.0.0.1:15721/v1"\nwire_api = "responses"\nmodel = "deepseek-v4-pro"\nmodel_provider = "openai"\nexperimental_bearer_token = "PROXY_MANAGED"\n'
})

db.execute("UPDATE providers SET settings_config = ? WHERE id='default' AND app_type='codex'", (settings,))

# Fix 2: Update meta
db.execute("UPDATE providers SET meta = '{\"commonConfigEnabled\":true}' WHERE id='default' AND app_type='codex'")

# Fix 3: Delete old proxy backup (has OpenAI key)
db.execute("DELETE FROM proxy_live_backup WHERE app_type = 'codex'")

# Fix 4: Ensure proxy enabled
db.execute("UPDATE proxy_config SET proxy_enabled=1, enabled=1, live_takeover_active=1 WHERE app_type='codex'")

# Fix 5: Set endpoint to translation proxy
db.execute("DELETE FROM provider_endpoints WHERE provider_id='default'")
db.execute("INSERT INTO provider_endpoints (provider_id, app_type, url, added_at) VALUES ('default', 'codex', 'http://127.0.0.1:18888/v1', 1784272000000)")

db.commit()

# Verify
row = db.execute("SELECT settings_config FROM providers WHERE id='default' AND app_type='codex'").fetchone()
cfg = json.loads(row[0])
print("AUTH:", cfg.get('auth',{}).get('OPENAI_API_KEY','')[:20]+'...')
print("CONFIG:")
print(cfg.get('config',''))
print()
print("Backup count:", db.execute("SELECT COUNT(*) FROM proxy_live_backup WHERE app_type='codex'").fetchone()[0])
print("Endpoint:", db.execute("SELECT url FROM provider_endpoints WHERE provider_id='default'").fetchone()[0])

db.close()
print("\nDone! Now restart CC Switch...")
