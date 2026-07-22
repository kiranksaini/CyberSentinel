import sqlite3

conn = sqlite3.connect("phishshield.db")

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS scan_history(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    url TEXT,
    prediction TEXT,
    confidence REAL,
    scan_time DATETIME DEFAULT (datetime('now', '+5 hours', '+30 minutes'))
)
""")

conn.commit()
conn.close()

print("Database Created Successfully")