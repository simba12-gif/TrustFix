import urllib.request
import json
import sys

BASE = "http://localhost:5000"

def get(path):
    r = urllib.request.urlopen(BASE + path, timeout=5)
    return json.loads(r.read())

def post(path, data):
    req = urllib.request.Request(BASE+path,
        data=json.dumps(data).encode(),
        headers={"Content-Type":"application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())

def run_tests():
    sys.stdout.reconfigure(encoding='utf-8')
    print("=" * 60)
    print("  Testing Hourly Duration-Based Bookings")
    print("=" * 60)
    
    # 1. Create a booking at 10:00 AM (Plumbing Repair is 2h duration by default)
    # Service ID 2 is Plumbing Leak Repair
    print("\n[Test 1] Booking Plumbing Repair at 10:00 AM...")
    code, res = post("/api/smart-book", {
        "customer_id": 9,
        "service_id": 2,
        "date": "2026-06-22",
        "time": "10:00"
    })
    print(f"Response Code: {code}")
    print(f"Response: {res}")
    
    if code != 200:
        print("❌ Test 1 failed! Let's check if the booking already exists.")
    else:
        print("✅ Test 1 passed!")

    # 2. Attempt to book at 11:00 AM (overlapping with 10:00 AM - 12:00 PM)
    print("\n[Test 2] Booking Plumbing Repair at 11:00 AM (Should fail due to overlap)...")
    code2, res2 = post("/api/smart-book", {
        "customer_id": 9,
        "service_id": 2,
        "date": "2026-06-22",
        "time": "11:00"
    })
    print(f"Response Code: {code2}")
    if code2 == 409:
        print("✅ Test 2 passed! Overlap correctly blocked.")
        print(f"  Conflict Message: {res2.get('message')}")
        print(f"  Alt slots: {res2.get('alt_slots')}")
        print(f"  Alt providers in same area: {len(res2.get('alt_providers', []))}")
        print(f"  Nearby providers: {len(res2.get('nearby_providers', []))}")
    else:
        print("❌ Test 2 failed! Overlapping booking was not blocked.")

    # 3. Attempt to book at 12:00 PM (no overlap, since 10:00 - 12:00 booking ends at 12:00)
    print("\n[Test 3] Booking Plumbing Repair at 12:00 PM (Should succeed)...")
    code3, res3 = post("/api/smart-book", {
        "customer_id": 9,
        "service_id": 2,
        "date": "2026-06-22",
        "time": "12:00"
    })
    print(f"Response Code: {code3}")
    print(f"Response: {res3}")
    if code3 == 200:
        print("✅ Test 3 passed! Exact back-to-back booking allowed.")
    else:
        print("❌ Test 3 failed!")

if __name__ == "__main__":
    run_tests()
