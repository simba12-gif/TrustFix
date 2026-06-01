import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import mysql.connector
from db_config import get_db_connection

def delete_bookings():
    sys.stdout.reconfigure(encoding='utf-8')
    conn = get_db_connection()
    if not conn:
        print("Failed to connect to database.")
        return
    cursor = conn.cursor()
    
    booking_ids = (40, 41, 42, 43, 44, 45)
    print(f"Attempting to remove bookings: {booking_ids} from the database...")
    
    try:
        # Delete related reviews
        cursor.execute("DELETE FROM Reviews WHERE booking_id IN (%s, %s, %s, %s, %s, %s)", booking_ids)
        print(f"Deleted related Reviews (Rows affected: {cursor.rowcount})")
        
        # Delete related complaints
        cursor.execute("DELETE FROM Complaints WHERE booking_id IN (%s, %s, %s, %s, %s, %s)", booking_ids)
        print(f"Deleted related Complaints (Rows affected: {cursor.rowcount})")
        
        # Delete related payments
        cursor.execute("DELETE FROM Payments WHERE booking_id IN (%s, %s, %s, %s, %s, %s)", booking_ids)
        print(f"Deleted related Payments (Rows affected: {cursor.rowcount})")
        
        # Delete bookings
        cursor.execute("DELETE FROM Bookings WHERE booking_id IN (%s, %s, %s, %s, %s, %s)", booking_ids)
        print(f"Deleted Bookings (Rows affected: {cursor.rowcount})")
        
        conn.commit()
        print("Successfully removed all specified bookings and their related transactions from the database!")
        
    except Exception as e:
        conn.rollback()
        print(f"Error during deletion: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    delete_bookings()
