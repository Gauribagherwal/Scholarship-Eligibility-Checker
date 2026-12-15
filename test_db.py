
import sqlite3
from config import Config

conn = sqlite3.connect(Config.DATABASE)
cursor = conn.cursor()

cursor.execute("""
SELECT name FROM sqlite_master
WHERE type='table' AND name NOT LIKE 'sqlite_%'
ORDER BY name
""")

tables = cursor.fetchall()

print("Database Connection Successful!")
print("Total Tables:", len(tables))

for table in tables:
    print("-", table[0])

conn.close()

print("Database Test Completed!")

