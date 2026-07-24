import sqlite3, json, time

db = sqlite3.connect(r'C:\Users\suandetian\.cc-switch\cc-switch.db')

# T粒 API Key from the browser
API_KEY = "sk-qrcKlJJn2jFAg7g9LjjywDkklF7WnTgZhz9ezF5ErGR0lRBd"

# Build Codex TOML config
codex_toml = '''model = "deepseek-v4-pro"
model_provider = "wiselink"
model_catalog_json = "C:\\\\Users\\\\suandetian\\\\.codex\\\\models_catalog.json"

[model_providers.wiselink]
name = "T粒加油站"
base_url = "https://api.wiselink.cc/v1"
wire_api = "responses"
'''

# Build settings_config JSON
settings = json.dumps({
    "auth": {
        "auth_mode": "apikey",
        "OPENAI_API_KEY": API_KEY
    },
    "config": codex_toml
})

now_ms = int(time.time() * 1000)

# Step 1: Unset current codex providers
db.execute("UPDATE providers SET is_current = 0 WHERE app_type = 'codex'")

# Step 2: Check if wiselink provider exists
existing = db.execute("SELECT id FROM providers WHERE id = 'wiselink'").fetchone()
if existing:
    # Update existing
    db.execute("""
        UPDATE providers 
        SET settings_config = ?, name = ?, website_url = ?, category = ?, 
            is_current = 1, meta = ?, provider_type = ?
        WHERE id = 'wiselink'
    """, (settings, 'T粒加油站', 'https://t.wiselink.cc', 'custom', 
          '{"commonConfigEnabled":true}', None))
    print("Updated existing wiselink provider")
else:
    # Insert new
    db.execute("""
        INSERT INTO providers (id, app_type, name, settings_config, website_url, category, 
            created_at, is_current, in_failover_queue, cost_multiplier, meta, provider_type)
        VALUES (?, 'codex', ?, ?, ?, 'custom', ?, 1, 0, '1.0', ?, NULL)
    """, ('wiselink', 'T粒加油站', settings, 'https://t.wiselink.cc', now_ms,
          '{"commonConfigEnabled":true}'))
    print("Inserted new wiselink provider")

db.commit()

# Verify
print("\n=== Current Codex Providers ===")
rows = db.execute("SELECT id, name, is_current, category FROM providers WHERE app_type = 'codex'").fetchall()
for r in rows:
    print(r)

db.close()
print("\nDone!")
