import sqlite3

conn = sqlite3.connect("monitor.db")

records = conn.execute(
    "SELECT * FROM system_history LIMIT 5"
).fetchall()

for record in records:
    print(record)

conn.close()