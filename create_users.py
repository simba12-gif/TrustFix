import os
import sys

# Ensure we can import from db_config
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from db_config import get_db_connection

def create_users():
    conn = get_db_connection()
    if not conn:
        print("Failed to connect to db")
        return
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Create a Normal User (Customer)
        cursor.execute("""
            INSERT INTO Users (name, email, password, role, area_id) 
            VALUES (%s, %s, %s, %s, %s)
        """, ("Jane Doe", "jane@example.com", "password123", "Customer", 1))
        customer_id = cursor.lastrowid
        print(f"Created Normal User: jane@example.com (ID: {customer_id})")

        # Create a Provider User
        cursor.execute("""
            INSERT INTO Users (name, email, password, role, area_id) 
            VALUES (%s, %s, %s, %s, %s)
        """, ("Bob The Builder", "bob@example.com", "password123", "Provider", 2))
        provider_user_id = cursor.lastrowid
        print(f"Created Provider User: bob@example.com (ID: {provider_user_id})")

        # Add to Providers Table
        cursor.execute("""
            INSERT INTO Providers (user_id, primary_service, status, reliability_score)
            VALUES (%s, %s, %s, %s)
        """, (provider_user_id, "Carpentry", "Approved", 98))
        provider_id = cursor.lastrowid
        
        # Add a Service for the Provider
        cursor.execute("""
            INSERT INTO Services (provider_id, title, category, description, price, availability)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (provider_id, "Custom Furniture Assembly", "Carpentry", "Expert assembly of all types of furniture.", 500.00, "Available"))
        
        print(f"Created Service Provider profile for Bob (Provider ID: {provider_id})")
        
        conn.commit()
        print("Successfully created test users in the database!")
        
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    create_users()
