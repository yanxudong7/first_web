import sqlite3, json

db = sqlite3.connect(r'C:\Users\suandetian\.cc-switch\cc-switch.db')

T_KEY = "sk-qrcKlJJn2jFAg7g9LjjywDkklF7WnTgZhz9ezF5ErGR0lRBd"

# Try multiple config formats to store the API endpoint
settings = json.dumps({
    "auth": {
        "auth_mode": "custom",
        "OPENAI_API_KEY": T_KEY,
    },
    "config": 'model = "deepseek-v4-pro"\nmodel_provider = "openai"\nbase_url = "https://api.wiselink.cc/v1"\nwire_api = "responses"\nmodel_catalog_json = "C:\\\\Users\\\\suandetian\\\\.codex\\\\models_catalog.json"\nexperimental_bearer_token = "PROXY_MANAGED"\n'
})

# Store endpoint in provider_endpoints table
db.execute("DELETE FROM provider_endpoints WHERE provider_id = 'default' AND app_type = 'codex'")
db.execute("""
    INSERT INTO provider_endpoints (provider_id, app_type, url, added_at)
    VALUES ('default', 'codex', 'https://api.wiselink.cc/v1', 1784270000000)
""")

# Update default provider
db.execute("""
    UPDATE providers SET settings_config = ?, name = 'T粒加油站', website_url = 'https://t.wiselink.cc', 
    is_current = 1, meta = '{\"commonConfigEnabled\":true,\"customEndpoint\":\"https://api.wiselink.cc/v1\"}'
    WHERE id = 'default' AND app_type = 'codex'
""", (settings,))

# Enable proxy fully
db.execute("""
    UPDATE proxy_config SET proxy_enabled = 1, enabled = 1, live_takeover_active = 1
    WHERE app_type = 'codex'
""")

db.commit()

# Verify endpoints
print("Provider endpoints:")
for r in db.execute("SELECT * FROM provider_endpoints").fetchall():
    print(r)

print("\nProviders:")
for r in db.execute("SELECT id, name, is_current FROM providers WHERE app_type = 'codex'").fetchall():
    print(r)

print("\nProxy config:")
for r in db.execute("SELECT * FROM proxy_config WHERE app_type = 'codex'").fetchall():
    print(r)

db.close()
