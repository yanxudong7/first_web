import sqlite3, json

db = sqlite3.connect(r'C:\Users\suandetian\.cc-switch\cc-switch.db')

# Fix: Add base_url to settings_config so CC Switch knows where to forward
settings = json.dumps({
    "auth": {
        "auth_mode": "apikey",
        "OPENAI_API_KEY": "***",
        "base_url": "http://127.0.0.1:18888/v1"
    },
    "config": 'model = "deepseek-v4-pro"\nmodel_provider = "openai"\nexperimental_bearer_token = "PROXY_MANAGED"\n'
})

db.execute("UPDATE providers SET settings_config = ? WHERE id = 'default' AND app_type = 'codex'", (settings,))
db.execute("UPDATE proxy_config SET proxy_enabled=1, enabled=1, live_takeover_active=1 WHERE app_type='codex'")
db.commit()

# Verify
row = db.execute("SELECT settings_config FROM providers WHERE id='default' AND app_type='codex'").fetchone()
cfg = json.loads(row[0])
print(f"auth: {json.dumps(cfg['auth'], indent=2)}")
print(f"Endpoint: {db.execute('SELECT url FROM provider_endpoints WHERE provider_id=\"default\"').fetchone()}")

db.close()
print("\nDone! Restarting CC Switch...")
