import sqlite3

db = sqlite3.connect(r'C:\Users\suandetian\.cc-switch\cc-switch.db')

# Enable Codex proxy and routing
db.execute("""
    UPDATE proxy_config 
    SET proxy_enabled = 1, enabled = 1, live_takeover_active = 1
    WHERE app_type = 'codex'
""")

db.commit()

# Verify
rows = db.execute("SELECT app_type, proxy_enabled, enabled, live_takeover_active FROM proxy_config").fetchall()
for r in rows:
    print(r)

db.close()
print("Proxy enabled for Codex!")
