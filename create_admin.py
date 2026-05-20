import mysql.connector

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Simba@1205",
    database="trustfix_db"
)
cursor = db.cursor(dictionary=True)

# Check if admin already exists
cursor.execute("SELECT user_id, name, email, password, role FROM Users WHERE role='Admin'")
admins = cursor.fetchall()

if admins:
    print("Existing admin account(s):")
    for a in admins:
        print(f"  Email: {a['email']}  |  Password: {a['password']}")
    print("\nAdmin already exists. No action needed.")
else:
    cursor.execute(
        "INSERT INTO Users (name, email, password, role, area_id) VALUES (%s,%s,%s,%s,%s)",
        ("System Admin", "admin@trustfix.com", "Admin@123", "Admin", 7)
    )
    db.commit()
    print("Admin created successfully!")
    print("  Email   : admin@trustfix.com")
    print("  Password: Admin@123")

cursor.close()
db.close()
