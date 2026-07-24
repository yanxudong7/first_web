import sqlite3, json

db = sqlite3.connect(r'C:\Users\suandetian\.cc-switch\cc-switch.db')

KEY = "sk-qrcKlJJn2jFAg7g9LjjywDkklF7WnTgZhz9ezF5ErGR0lRBd"

settings = json.dumps({
    "base_url": "http://127.0.0.1:18888/v1",
    "auth": {
        "auth_mode": "apikey",
        "OPENAI_API_KEY": KEY
    },
    "config": 'model = "deepseek-v4-pro"\nmodel_provider = "openai"\nexperimental_bearer_token = "PROXY_MANAGED"\n'
})

db.execute("UPDATE providers SET settings_config = ? WHERE id = 'default' AND app_type = 'codex'", (settings,))
db.commit()
print("CC Switch provider updated with real key")
db.close()
