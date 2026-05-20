from db_config import get_db_connection

def check_providers_schema():
    conn = get_db_connection()
    if not conn:
        print("Failed to connect")
        return
    cursor = conn.cursor()
    cursor.execute("DESCRIBE Providers")
    columns = cursor.fetchall()
    for col in columns:
        print(col)
    cursor.close()
    conn.close()

if __name__ == "__main__":
    check_providers_schema()
