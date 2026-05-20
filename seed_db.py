import mysql.connector
from db_config import get_db_connection

def seed_database():
    print("Connecting to DB...")
    conn = get_db_connection()
    if not conn:
        print("Failed to connect.")
        return
        
    cursor = conn.cursor()
    
    print("Reading trustfix_db.sql...")
    with open('trustfix_db.sql', 'r', encoding='utf-8') as f:
        sql_script = f.read()
        
    # Split the script into individual statements
    statements = [s.strip() for s in sql_script.split(';') if s.strip()]
    
    print("Executing statements...")
    for statement in statements:
        if statement:
            try:
                cursor.execute(statement)
            except Exception as e:
                print(f"Error on statement: {statement[:50]}... => {e}")
                
    conn.commit()
    print("Database seeded successfully!")
    
    cursor.execute("SELECT * FROM Users WHERE role = 'Admin'")
    admin = cursor.fetchone()
    print("Admin in DB:", admin)
    
    cursor.close()
    conn.close()

if __name__ == '__main__':
    seed_database()
