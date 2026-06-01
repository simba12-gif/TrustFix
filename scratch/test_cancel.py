import requests
import sys

def test_cancel():
    sys.stdout.reconfigure(encoding='utf-8')
    # Create booking first to get a valid ID
    payload = {
        "customer_id": 9,
        "service_id": 1,
        "date": "2026-06-30",
        "time": "15:00"
    }
    r = requests.post('http://localhost:5000/api/smart-book', json=payload)
    print("Booking Status Code:", r.status_code)
    print("Booking Response:", r.json())
    
    if r.status_code == 200:
        booking_id = r.json().get('booking_id')
        print(f"Cancelling booking {booking_id}...")
        
        # PUT request to update status to Cancelled
        r_put = requests.put(
            f'http://localhost:5000/api/bookings/{booking_id}/status',
            json={"status": "Cancelled"}
        )
        print("Cancel Status Code:", r_put.status_code)
        print("Cancel Response:", r_put.json())
        if r_put.status_code == 200:
            print("✅ Booking cancelled successfully without 500 error!")
        else:
            print("❌ Cancellation failed!")
    else:
        print("Could not create booking for test.")

if __name__ == "__main__":
    test_cancel()
