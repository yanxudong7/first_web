import sqlite3, json

db = sqlite3.connect(r'C:\Users\suandetian\.cc-switch\cc-switch.db')

# Try base_url at top level and in auth
settings = json.dumps({
    "base_url": "http://127.0.0.1:18888/v1",
    "auth": {
        "auth_mode": "apikey",
        "OPENAI_API_KEY": "***"
    },
    "config": 'model = "deepseek-v4-pro"\nmodel_provider = "openai"\nexperimental_bearer_token = "PROXY_MANAGED"\n'
})

db.execute("UPDATE providers SET settings_config = ? WHERE id = 'default' AND app_type = 'codex'", (settings,))
db.commit()

# Verify
row = db.execute("SELECT settings_config FROM providers WHERE id='default' AND app_type='codex'").fetchone()
print(json.dumps(json.loads(row[0]), indent=2, ensure_ascii=False)[:500])
db.close()
