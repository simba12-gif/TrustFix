import os
import sys
from db_config import get_db_connection

def create_mock_creds():
    conn = get_db_connection()
    if not conn:
        print("Failed to connect to database")
        return
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        # 1. Create Admin
        cursor.execute("DELETE FROM Users WHERE email IN (%s, %s, %s)", 
                       ("admin@trustfix.com", "user@trustfix.com", "pro@trustfix.com"))
        
        cursor.execute("""
            INSERT INTO Users (name, email, password, role, area_id) 
            VALUES (%s, %s, %s, %s, %s)
        """, ("System Admin", "admin@trustfix.com", "admin123", "Admin", 7)) # Nazarbad
        print("Created Admin: admin@trustfix.com / admin123")

        # 2. Create Customer
        cursor.execute("""
            INSERT INTO Users (name, email, password, role, area_id) 
            VALUES (%s, %s, %s, %s, %s)
        """, ("Mock Customer", "user@trustfix.com", "user123", "Customer", 1)) # Vijayanagar
        print("Created Customer: user@trustfix.com / user123")

        # 3. Create Provider
        cursor.execute("""
            INSERT INTO Users (name, email, password, role, area_id) 
            VALUES (%s, %s, %s, %s, %s)
        """, ("Elite Provider", "pro@trustfix.com", "pro123", "Provider", 1)) # Vijayanagar
        p_user_id = cursor.lastrowid
        
        cursor.execute("""
            INSERT INTO Providers (user_id, primary_service, status, reliability_score)
            VALUES (%s, %s, %s, %s)
        """, (p_user_id, "Plumbing", "Approved", 95))
        p_id = cursor.lastrowid
        
        cursor.execute("""
            INSERT INTO Services (provider_id, title, category, description, price, availability)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (p_id, "Expert Leak Repair", "Plumbing", "Professional repair for all pipe leaks.", 450.00, "Available"))
        
        print("Created Provider: pro@trustfix.com / pro123")
        
        conn.commit()
        print("\nAll mock credentials created successfully.")
        
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    create_mock_creds()
