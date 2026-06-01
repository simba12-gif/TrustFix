import requests
import json
from datetime import datetime

def test_booking():
    try:
        # Create a booking for 4:30 PM (16:30)
        # Assuming user 9 and service 1 exist
        payload = {
            "customer_id": 9,
            "service_id": 1,
            "date": "2026-05-20",
            "time": "16:30"
        }
        r = requests.post('http://localhost:5000/api/smart-book', json=payload)
        if r.status_code == 200 or r.status_code == 201:
            print("Booking created successfully")
            booking_id = r.json().get('booking_id')
            
            # Now fetch it
            r_get = requests.get('http://localhost:5000/api/admin/bookings')
            if r_get.ok:
                all_b = r_get.json()
                # Find our booking
                b = next((x for x in all_b if x['booking_id'] == booking_id), None)
                if b:
                    print("Stored booking date:", b['booking_date'])
                else:
                    print("Booking not found in list")
        else:
            print("Booking failed:", r.status_code, r.text)
    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    test_booking()
