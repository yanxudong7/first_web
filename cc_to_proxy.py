import sqlite3, json

db = sqlite3.connect(r'C:\Users\suandetian\.cc-switch\cc-switch.db')

T_KEY = "***"

# Point CC Switch's Codex endpoint to our translation proxy
db.execute("DELETE FROM provider_endpoints WHERE provider_id = 'default' AND app_type = 'codex'")
db.execute("""
    INSERT INTO provider_endpoints (provider_id, app_type, url, added_at)
    VALUES ('default', 'codex', 'http://127.0.0.1:18888/v1', 1784272000000)
""")

# Update default provider
settings = json.dumps({
    "auth": {
        "auth_mode": "apikey",
        "OPENAI_API_KEY": "sk-tli-proxy"
    },
    "config": 'model = "deepseek-v4-pro"\nmodel_provider = "openai"\nmodel_catalog_json = "C:\\\\Users\\\\suandetian\\\\.codex\\\\models_catalog.json"\nexperimental_bearer_token = "PROXY_MANAGED"\n'
})

db.execute("""
    UPDATE providers SET settings_config = ?, is_current = 1
    WHERE id = 'default' AND app_type = 'codex'
""", (settings,))

# Ensure proxy enabled
db.execute("UPDATE proxy_config SET proxy_enabled = 1, enabled = 1, live_takeover_active = 1 WHERE app_type = 'codex'")

db.commit()
print("CC Switch now points to translation proxy!")
print("Codex -> CC Switch(15721) -> Tli Proxy(18888) -> T粒 API")

# Verify
for r in db.execute("SELECT * FROM provider_endpoints WHERE provider_id = 'default'").fetchall():
    print(f"Endpoint: {r}")
for r in db.execute("SELECT app_type, proxy_enabled, enabled, live_takeover_active FROM proxy_config WHERE app_type = 'codex'").fetchall():
    print(f"Proxy: {r}")
db.close()
