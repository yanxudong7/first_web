import sqlite3, json
db = sqlite3.connect(r'C:\Users\suandetian\.cc-switch\cc-switch.db')
row = db.execute("SELECT settings_config, meta FROM providers WHERE id='default' AND app_type='codex'").fetchone()
cfg = json.loads(row[0])
print('auth:', json.dumps(cfg.get('auth',{})))
print('config:', cfg.get('config','')[:300])
print('meta:', row[1][:200] if row[1] else 'None')
print()
for r in db.execute('SELECT * FROM proxy_live_backup').fetchall():
    print('backup app_type:', r[0])
    print('backup config:', str(r[1])[:300])
db.close()
