import sqlite3
from pathlib import Path

db_path = Path("f:/javis/sub_server/db/javis.db")
email = "hyeonseogim047@gmail.com"

if not db_path.exists():
    print(f"Error: Database not found at {db_path}")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    cursor.execute("UPDATE cb_users SET role = 'admin' WHERE email = ?", (email,))
    if cursor.rowcount > 0:
        print(f"Successfully updated role for {email} to admin.")
    else:
        print(f"User {email} not found in database. They should sign up first.")
    conn.commit()
except Exception as e:
    print(f"Error: {e}")
finally:
    conn.close()
