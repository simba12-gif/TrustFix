import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from db_config import get_db_connection

def migrate():
    sys.stdout.reconfigure(encoding='utf-8')
    conn = get_db_connection()
    if not conn:
        print("Failed to connect.")
        return
    cursor = conn.cursor()
    try:
        print("Altering Bookings table status ENUM to support 'Accepted' and 'Rejected' statuses...")
        cursor.execute("""
            ALTER TABLE Bookings 
            MODIFY COLUMN status ENUM('Pending', 'Accepted', 'Confirmed', 'Completed', 'Cancelled', 'Rejected') 
            DEFAULT 'Pending'
        """)
        conn.commit()
        print("Successfully updated Bookings status ENUM!")
    except Exception as e:
        conn.rollback()
        print(f"Error: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    migrate()
