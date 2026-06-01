import mysql.connector
from db_config import get_db_connection

def migrate():
    conn = get_db_connection()
    if not conn:
        print("Failed to connect to database.")
        return
    cursor = conn.cursor()
    
    try:
        # 1. Add duration_hours to Services
        print("Checking/Adding duration_hours to Services table...")
        cursor.execute("SHOW COLUMNS FROM Services LIKE 'duration_hours'")
        if not cursor.fetchone():
            cursor.execute("ALTER TABLE Services ADD COLUMN duration_hours INT DEFAULT 2")
            print("Successfully added duration_hours to Services.")
        else:
            print("duration_hours column already exists in Services.")

        # 2. Update existing services with realistic defaults
        print("Updating existing services with realistic defaults...")
        cursor.execute("UPDATE Services SET duration_hours = 4 WHERE category = 'Cleaning'")
        cursor.execute("UPDATE Services SET duration_hours = 3 WHERE category = 'Cooking'")
        cursor.execute("UPDATE Services SET duration_hours = 1 WHERE category = 'Car Wash'")
        cursor.execute("UPDATE Services SET duration_hours = 2 WHERE category IN ('Plumbing', 'Electrical', 'Carpentry', 'Gardening')")
        print("Updated durations based on category.")

        # 3. Add booking_start_time and booking_end_time to Bookings
        print("Checking/Adding start/end datetimes to Bookings table...")
        cursor.execute("SHOW COLUMNS FROM Bookings LIKE 'booking_start_time'")
        if not cursor.fetchone():
            cursor.execute("ALTER TABLE Bookings ADD COLUMN booking_start_time DATETIME")
            print("Successfully added booking_start_time to Bookings.")
        else:
            print("booking_start_time already exists in Bookings.")

        cursor.execute("SHOW COLUMNS FROM Bookings LIKE 'booking_end_time'")
        if not cursor.fetchone():
            cursor.execute("ALTER TABLE Bookings ADD COLUMN booking_end_time DATETIME")
            print("Successfully added booking_end_time to Bookings.")
        else:
            print("booking_end_time already exists in Bookings.")

        # 4. Migrate existing bookings start/end times
        print("Populating start/end times for existing bookings...")
        cursor.execute("""
            UPDATE Bookings b 
            JOIN Services s ON b.service_id = s.service_id 
            SET b.booking_start_time = b.booking_date, 
                b.booking_end_time = DATE_ADD(b.booking_date, INTERVAL s.duration_hours HOUR)
        """)
        conn.commit()
        print("Database migration completed successfully!")
        
    except Exception as e:
        conn.rollback()
        print(f"Error during migration: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    migrate()
