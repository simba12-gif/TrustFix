from db_config import get_db_connection

def update_schema():
    conn = get_db_connection()
    if not conn:
        print("Failed to connect to database")
        return
    
    cursor = conn.cursor()
    try:
        # Add Suspended to ENUM
        cursor.execute("ALTER TABLE Providers MODIFY COLUMN status ENUM('Approved', 'Pending', 'Rejected', 'Suspended') DEFAULT 'Pending'")
        conn.commit()
        print("Successfully added 'Suspended' status to Providers table.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    update_schema()
