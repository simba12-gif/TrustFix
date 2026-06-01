import mysql.connector
import random

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Simba@1205',
    'database': 'trustfix_db'
}

def update_phones():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    cursor.execute("SELECT user_id FROM Users WHERE phone IS NULL OR phone = ''")
    users = cursor.fetchall()
    
    for (user_id,) in users:
        phone = f"{random.randint(6, 9)}{random.randint(0, 999999999):09d}"
        cursor.execute("UPDATE Users SET phone = %s WHERE user_id = %s", (phone, user_id))
        
    conn.commit()
    print(f"Updated {len(users)} users with phone numbers.")
    cursor.close()
    conn.close()

if __name__ == "__main__":
    update_phones()
