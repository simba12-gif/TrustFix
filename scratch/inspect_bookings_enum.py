import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from db_config import get_db_connection

def inspect():
    conn = get_db_connection()
    if not conn:
        print("Failed to connect.")
        return
    cursor = conn.cursor()
    cursor.execute("SHOW COLUMNS FROM Bookings LIKE 'status'")
    print(cursor.fetchone())
    cursor.close()
    conn.close()

if __name__ == "__main__":
    inspect()
