import mysql.connector

def clear_all_data():
    try:
        db = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Simba@1205",
            database="trustfix_db"
        )
        cursor = db.cursor()

        print("Clearing database tables...")

        # Order to handle foreign key dependencies
        tables = [
            "complaints",
            "reviews",
            "payments",
            "bookings",
            "services",
            "providers",
            "users"
        ]

        # Use individual deletes to respect constraints in order
        for table in tables:
            cursor.execute(f"DELETE FROM {table}")
            print(f" - Cleared table: {table}")

        # Reset Auto-increments
        for table in tables:
            cursor.execute(f"ALTER TABLE {table} AUTO_INCREMENT = 1")

        db.commit()
        print("\nSuccess: All user/provider data cleared. Database is now clean.")

    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        if 'db' in locals() and db.is_connected():
            cursor.close()
            db.close()

if __name__ == "__main__":
    clear_all_data()
