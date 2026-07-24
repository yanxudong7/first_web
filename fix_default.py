import sqlite3, json

db = sqlite3.connect(r'C:\Users\suandetian\.cc-switch\cc-switch.db')

T_KEY = "sk-qrcKlJJn2jFAg7g9LjjywDkklF7WnTgZhz9ezF5ErGR0lRBd"

# Update the default provider's settings to use T粒 API
settings = json.dumps({
    "auth": {
        "auth_mode": "apikey",
        "OPENAI_API_KEY": T_KEY
    },
    "config": 'base_url = "http://127.0.0.1:15721/v1"\nwire_api = "responses"\nmodel = "deepseek-v4-pro"\nmodel_provider = "openai"\nexperimental_bearer_token = "PROXY_MANAGED"\n'
})

db.execute("""
    UPDATE providers SET settings_config = ?, name = 'T粒加油站'
    WHERE id = 'default' AND app_type = 'codex'
""", (settings,))

# Set default as current
db.execute("UPDATE providers SET is_current = 0 WHERE app_type = 'codex' AND id != 'default'")
db.execute("UPDATE providers SET is_current = 1 WHERE id = 'default' AND app_type = 'codex'")

db.commit()

# Verify
rows = db.execute("SELECT id, name, is_current FROM providers WHERE app_type = 'codex'").fetchall()
for r in rows:
    print(r)

db.close()
print("Updated default provider with T粒 API key!")
