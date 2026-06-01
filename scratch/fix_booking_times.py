import mysql.connector
from db_config import get_db_connection

def normalize_times():
    conn = get_db_connection()
    if not conn:
        print("Failed to connect to database.")
        return
    
    cursor = conn.cursor()
    # Normalize times that are outside 08:00 - 19:00 to 10:00 AM
    query = """
    UPDATE Bookings 
    SET booking_date = DATE_FORMAT(booking_date, '%Y-%m-%d 10:00:00') 
    WHERE TIME(booking_date) < '08:00:00' OR TIME(booking_date) > '19:00:00'
    """
    try:
        cursor.execute(query)
        conn.commit()
        print(f"Successfully updated {cursor.rowcount} bookings with unrealistic times.")
    except Exception as e:
        print(f"Error updating bookings: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    normalize_times()
