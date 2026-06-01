import requests
import sys

def test_payments():
    sys.stdout.reconfigure(encoding='utf-8')
    print("============================================================")
    print("  Testing Payments System API Flow")
    print("============================================================")

    # 1. Create a mock booking
    payload = {
        "customer_id": 9,
        "service_id": 1,
        "date": "2026-08-01",
        "time": "10:00"
    }
    r = requests.post('http://localhost:5000/api/smart-book', json=payload)
    print("[1] Create Booking Status Code:", r.status_code)
    print("[1] Booking Response:", r.json())
    
    if r.status_code != 200:
        print("❌ Could not create booking for test.")
        return
        
    booking_id = r.json().get('booking_id')
    
    # 2. Try paying immediately when status is still Pending (Should fail)
    pay_payload = {
        "booking_id": booking_id,
        "amount": 400.0,
        "method": "UPI"
    }
    r_pay_pending = requests.post('http://localhost:5000/api/payments', json=pay_payload)
    print("[2] Pay Pending Booking Status Code:", r_pay_pending.status_code)
    print("[2] Pay Pending Response:", r_pay_pending.json())
    if r_pay_pending.status_code == 400:
        print("✅ Correctly rejected payment for Pending booking!")
    else:
        print("❌ Failed: payment was allowed for Pending booking!")

    # 3. Accept booking (Status becomes 'Accepted')
    r_accept = requests.put(
        f'http://localhost:5000/api/bookings/{booking_id}/status',
        json={"status": "Accepted"}
    )
    print("[3] Accept Booking Status Code:", r_accept.status_code)
    print("[3] Accept Response:", r_accept.json())
    
    # 4. Pay using UPI (Should succeed)
    r_pay_success = requests.post('http://localhost:5000/api/payments', json=pay_payload)
    print("[4] Pay Accepted (UPI) Status Code:", r_pay_success.status_code)
    print("[4] Pay Accepted (UPI) Response:", r_pay_success.json())
    if r_pay_success.status_code == 200 and r_pay_success.json().get('status') == 'Completed':
        print("✅ Correctly processed UPI payment!")
    else:
        print("❌ Failed: payment processing error!")

    # 5. Try to double pay (Should fail)
    r_double_pay = requests.post('http://localhost:5000/api/payments', json=pay_payload)
    print("[5] Double Pay Status Code:", r_double_pay.status_code)
    print("[5] Double Pay Response:", r_double_pay.json())
    if r_double_pay.status_code == 400:
        print("✅ Correctly rejected double payment!")
    else:
        print("❌ Failed: double payment was allowed!")

    # 6. Create another booking to test Cash payment flow
    payload_cash = {
        "customer_id": 9,
        "service_id": 1,
        "date": "2026-08-01",
        "time": "12:00"
    }
    r_cash_book = requests.post('http://localhost:5000/api/smart-book', json=payload_cash)
    booking_id_cash = r_cash_book.json().get('booking_id')
    
    # Accept the cash booking
    requests.put(
        f'http://localhost:5000/api/bookings/{booking_id_cash}/status',
        json={"status": "Accepted"}
    )
    
    # Pay using Cash (Should succeed but stay Pending)
    pay_payload_cash = {
        "booking_id": booking_id_cash,
        "amount": 400.0,
        "method": "Cash"
    }
    r_pay_cash = requests.post('http://localhost:5000/api/payments', json=pay_payload_cash)
    print("[6] Pay Accepted (Cash) Status Code:", r_pay_cash.status_code)
    print("[6] Pay Accepted (Cash) Response:", r_pay_cash.json())
    if r_pay_cash.status_code == 200 and r_pay_cash.json().get('status') == 'Pending':
        print("✅ Correctly processed Cash payment as Pending status!")
    else:
        print("❌ Failed: Cash payment logic error!")

    # 7. Check Admin Payments Summary
    r_admin = requests.get('http://localhost:5000/api/admin/payments/summary')
    print("[7] Admin Summary Status Code:", r_admin.status_code)
    if r_admin.status_code == 200:
        admin_data = r_admin.json()
        print("[7] Admin Revenue:", admin_data.get('revenue_summary'))
        print("[7] Admin Total Txns:", admin_data.get('total_transactions'))
        print("✅ Admin payments summary API is working perfectly!")
    else:
        print("❌ Failed to query Admin Payments Summary API!")

if __name__ == "__main__":
    test_payments()
