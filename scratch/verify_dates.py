import requests
import json

def check_dates():
    try:
        # Check customer bookings for user 9 (from seed data)
        r = requests.get('http://localhost:5000/api/bookings/customer/9')
        if r.ok:
            bookings = r.json()
            if bookings:
                print("Booking date from API:", bookings[0]['booking_date'])
            else:
                print("No bookings found for user 9")
        else:
            print("API Error:", r.status_code)
    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    check_dates()
