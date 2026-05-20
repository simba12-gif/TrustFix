import urllib.request, json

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

# 1. Provider availability
print("== Provider Availability (provider_id=1) ==")
data = get("/api/provider/1/availability?date=2026-05-20")
print(f"  Status: {data['status']}")
print(f"  Next available: {data['next_available']}")
print(f"  Slots: {[s['label'] for s in data['slots'][:4]]}...")

# 2. All provider statuses
print("\n== Provider Status Map (first 5) ==")
sm = get("/api/providers/status")
for pid, st in list(sm.items())[:5]:
    print(f"  Provider {pid}: {st}")

# 3. Nearby areas for Vijayanagar (area_id=1)
print("\n== Nearby Areas for Vijayanagar ==")
nb = get("/api/areas/nearby/1")
print(f"  {[a['name'] for a in nb]}")

# 4. Smart book (no conflict)
print("\n== Smart Book (valid future slot) ==")
code, res = post("/api/smart-book", {
    "customer_id": 852, "service_id": 1,
    "date": "2026-05-25", "time": "10:00"
})
print(f"  HTTP {code}: {res}")

# 5. Smart book same slot again (conflict)
print("\n== Smart Book (conflict – same slot) ==")
code2, res2 = post("/api/smart-book", {
    "customer_id": 852, "service_id": 1,
    "date": "2026-05-25", "time": "10:00"
})
print(f"  HTTP {code2}: conflict={res2.get('conflict')}")
print(f"  Alt slots: {res2.get('alt_slots')[:3]}")
print(f"  Alt providers: {len(res2.get('alt_providers',[]))} found")
print(f"  Nearby providers: {len(res2.get('nearby_providers',[]))} found")
