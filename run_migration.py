"""Apply migrate_availability.sql to the running trustfix_db."""
import mysql.connector, pathlib

sql = pathlib.Path("migrate_availability.sql").read_text()
db  = mysql.connector.connect(host="localhost", user="root",
                               password="Simba@1205", database="trustfix_db")
cur = db.cursor()
for stmt in sql.split(";"):
    stmt = stmt.strip()
    if stmt:
        try:
            cur.execute(stmt)
        except mysql.connector.Error as e:
            print(f"  [skip] {e}")
db.commit()
cur.close(); db.close()
print("Migration complete.")
