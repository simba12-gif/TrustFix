import mysql.connector
import sys

def mark_completed_bookings_paid():
    sys.stdout.reconfigure(encoding='utf-8')
    print("============================================================")
    print("  Marking Completed Bookings as Paid")
    print("============================================================")

    db = mysql.connector.connect(
        host="localhost", user="root",
        password="Simba@1205", database="trustfix_db"
    )
    cur = db.cursor(dictionary=True)

    # 1. Select all bookings with status 'Completed'
    cur.execute("""
        SELECT b.booking_id, b.service_id, s.price, b.status
        FROM Bookings b
        JOIN Services s ON b.service_id = s.service_id
        WHERE b.status = 'Completed'
    """)
    completed_bookings = cur.fetchall()
    
    print(f"Found {len(completed_bookings)} completed bookings.")
    
    updated_count = 0
    created_count = 0

    for b in completed_bookings:
        booking_id = b['booking_id']
        price = b['price']
        
        # Check if payment record already exists
        cur.execute("SELECT * FROM Payments WHERE booking_id = %s", (booking_id,))
        payment = cur.fetchone()
        
        if payment:
            if payment['status'] != 'Completed':
                # Update existing payment record to Completed
                cur.execute(
                    "UPDATE Payments SET status = 'Completed' WHERE booking_id = %s",
                    (booking_id,)
                )
                print(f"Updated Payment for Booking ID {booking_id} to Completed.")
                updated_count += 1
        else:
            # Create new payment record
            cur.execute(
                "INSERT INTO Payments (booking_id, amount, status, payment_method) VALUES (%s, %s, 'Completed', 'Card')",
                (booking_id, price)
            )
            print(f"Created new Payment for Booking ID {booking_id} (Amount: ₹{price}).")
            created_count += 1

    db.commit()
    cur.close(); db.close()

    print("------------------------------------------------------------")
    print(f"Execution complete:")
    print(f"  Payments updated to Completed: {updated_count}")
    print(f"  Payments created as Completed: {created_count}")
    print("============================================================")

if __name__ == "__main__":
    mark_completed_bookings_paid()
