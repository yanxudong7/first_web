import sqlite3, json

db = sqlite3.connect(r'C:\Users\suandetian\.cc-switch\cc-switch.db')

API_KEY = "sk-qrcKlJJn2jFAg7g9LjjywDkklF7WnTgZhz9ezF5ErGR0lRBd"

# Updated Codex TOML config with correct base_url to CC Switch proxy
codex_toml = '''base_url = "http://127.0.0.1:15721/v1"
wire_api = "responses"
model = "deepseek-v4-pro"
model_provider = "openai"
experimental_bearer_token = "PROXY_MANAGED"
'''

settings = json.dumps({
    "auth": {
        "auth_mode": "apikey",
        "OPENAI_API_KEY": API_KEY
    },
    "config": codex_toml
})

# Update the wiselink provider
db.execute("""
    UPDATE providers 
    SET settings_config = ?
    WHERE id = 'wiselink' AND app_type = 'codex'
""", (settings,))
db.commit()

# Verify
row = db.execute("SELECT id, name, is_current, settings_config FROM providers WHERE id = 'wiselink'").fetchone()
print(f"Provider: {row[0]}, name: {row[1]}, current: {row[2]}")
print(f"Config preview: {row[3][:200]}...")
db.close()
print("Updated!")
