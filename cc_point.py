import sqlite3

db = sqlite3.connect(r'C:\Users\suandetian\.cc-switch\cc-switch.db')

# Set CC Switch to forward to translation proxy
db.execute("DELETE FROM provider_endpoints WHERE provider_id = 'default'")
db.execute("""
    INSERT INTO provider_endpoints (provider_id, app_type, url, added_at) 
    VALUES ('default', 'codex', 'http://127.0.0.1:18888/v1', 1784272000000)
""")
db.execute("UPDATE proxy_config SET proxy_enabled=1, enabled=1, live_takeover_active=1 WHERE app_type='codex'")
db.commit()
print("CC Switch endpoint -> translation proxy (18888)")
db.close()
