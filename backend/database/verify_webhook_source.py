
import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "output" / "webhook_events.db"

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

print("\nWEBHOOK DATABASE TABLES")

cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
""")

tables = cursor.fetchall()

for table in tables:
    print("\nTable:", table[0])

    cursor.execute(f"PRAGMA table_info({table[0]})")

    for column in cursor.fetchall():
        print(column)

    cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
    print("Records:", cursor.fetchone()[0])

connection.close()
