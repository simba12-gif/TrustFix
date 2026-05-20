import mysql.connector

db = mysql.connector.connect(
    host="localhost", user="root",
    password="Simba@1205", database="trustfix_db"
)
cur = db.cursor(dictionary=True)
cur.execute("""
    SELECT u.user_id, u.name, u.email, u.password, u.role,
           a.name AS area, p.primary_service, p.reliability_score
    FROM Users u
    LEFT JOIN Providers p ON p.user_id = u.user_id
    LEFT JOIN Areas a ON a.area_id = u.area_id
    WHERE u.name LIKE '%Deepak%'
""")
rows = cur.fetchall()
cur.close(); db.close()

if not rows:
    print("No user found with name containing 'Prasad'.")
else:
    for r in rows:
        print("=" * 48)
        print(f"  Name     : {r['name']}")
        print(f"  Email    : {r['email']}")
        print(f"  Password : {r['password']}")
        print(f"  Role     : {r['role']}")
        print(f"  Area     : {r['area']}")
        print(f"  Service  : {r['primary_service']}")
        print(f"  Score    : {r['reliability_score']}")
        print("=" * 48)
