
import sqlite3

DB_NAME = "projects.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS projects(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        roll TEXT,
        title TEXT,
        description TEXT,
        video TEXT
    )
    """)

    conn.commit()
    conn.close()
