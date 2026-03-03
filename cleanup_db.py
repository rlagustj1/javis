import sqlite3
import os

db_path = r'f:\javis\sub_server\db\javis.db'
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    # Delete schedules with invalid dates like '다음주 일요일'
    # Valid dates should start with '202'
    cursor = conn.execute("SELECT id, title, due_date FROM schedules WHERE due_date NOT LIKE '202%'")
    invalid_rows = cursor.fetchall()
    
    print(f"Found {len(invalid_rows)} invalid records:")
    for row in invalid_rows:
        print(f"Deleting ID:{row[0]} | Title:{row[1]} | Date:{row[2]}")
        conn.execute("DELETE FROM schedules WHERE id = ?", (row[0],))
    
    conn.commit()
    conn.close()
    print("Cleanup complete.")
else:
    print("DB not found.")
