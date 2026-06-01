import requests
import json

def check_dates():
    try:
        r = requests.get('http://localhost:5000/api/admin/bookings')
        if r.ok:
            bookings = r.json()
            if bookings:
                print("First booking date from API:", bookings[0]['booking_date'])
                print("Type of date:", type(bookings[0]['booking_date']))
            else:
                print("No bookings found")
        else:
            print("API Error:", r.status_code)
    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    check_dates()
