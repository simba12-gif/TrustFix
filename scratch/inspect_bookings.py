import mysql.connector

db = mysql.connector.connect(
    host="localhost", user="root",
    password="Simba@1205", database="trustfix_db"
)
cur = db.cursor(dictionary=True)
cur.execute("""
    SELECT b.booking_id, b.service_id, b.customer_id, b.status, b.booking_date, 
           b.booking_start_time, b.booking_end_time,
           cu.name as customerName, pu.name as providerName, s.title as serviceTitle, s.duration_hours
    FROM Bookings b
    JOIN Services s ON b.service_id = s.service_id
    JOIN Providers pr ON s.provider_id = pr.provider_id
    JOIN Users pu ON pr.user_id = pu.user_id
    JOIN Users cu ON b.customer_id = cu.user_id
    ORDER BY b.booking_id DESC
    LIMIT 10
""")
rows = cur.fetchall()
cur.close(); db.close()

for r in rows:
    print("-" * 60)
    print(f"Booking ID   : {r['booking_id']}")
    print(f"Service      : {r['serviceTitle']} (ID: {r['service_id']})")
    print(f"Customer     : {r['customerName']} (ID: {r['customer_id']})")
    print(f"Provider     : {r['providerName']}")
    print(f"Status       : {r['status']}")
    print(f"Start Time   : {r['booking_start_time']}")
    print(f"End Time     : {r['booking_end_time']}")
    print(f"Svc Duration : {r['duration_hours']} hours")
