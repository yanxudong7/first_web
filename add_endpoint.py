import sqlite3, json

db = sqlite3.connect(r'C:\Users\suandetian\.cc-switch\cc-switch.db')

T_KEY = "sk-qrcKlJJn2jFAg7g9LjjywDkklF7WnTgZhz9ezF5ErGR0lRBd"

# Try adding base_url and other potential endpoint fields
settings = json.dumps({
    "auth": {
        "auth_mode": "apikey",
        "OPENAI_API_KEY": T_KEY,
        "base_url": "https://api.wiselink.cc/v1",
        "api_base": "https://api.wiselink.cc/v1",
        "endpoint": "https://api.wiselink.cc/v1"
    },
    "config": 'base_url = "http://127.0.0.1:15721/v1"\nwire_api = "responses"\nmodel = "deepseek-v4-pro"\nmodel_provider = "openai"\nexperimental_bearer_token = "PROXY_MANAGED"\n'
})

db.execute("""
    UPDATE providers SET settings_config = ?, name = 'T粒加油站'
    WHERE id = 'default' AND app_type = 'codex'
""", (settings,))
db.commit()

# Also try updating meta with URL
meta = json.dumps({"commonConfigEnabled": True, "apiBaseUrl": "https://api.wiselink.cc/v1"})
db.execute("UPDATE providers SET meta = ? WHERE id = 'default' AND app_type = 'codex'", (meta,))
db.commit()

print("Updated with endpoint info!")

# Check what we have now
row = db.execute("SELECT settings_config, meta FROM providers WHERE id = 'default' AND app_type = 'codex'").fetchone()
print(f"\nsettings_config:\n{row[0][:500]}")
print(f"\nmeta: {row[1]}")

db.close()
