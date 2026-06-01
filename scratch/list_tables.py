import mysql.connector

def get_all_tables():
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Simba@1205",
        database="trustfix_db"
    )
    cursor = db.cursor()
    cursor.execute("SHOW TABLES")
    for (table_name,) in cursor:
        print(table_name)
    db.close()

if __name__ == "__main__":
    get_all_tables()
