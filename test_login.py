import urllib.request
import json

# Test 1: Is the API alive?
try:
    req = urllib.request.urlopen("http://localhost:5000/api/health", timeout=5)
    print("API Health:", req.read().decode())
except Exception as e:
    print("API NOT REACHABLE:", e)
    exit()

# Test 2: Try admin login
data = json.dumps({"email": "admin@trustfix.com", "password": "admin123"}).encode()
req = urllib.request.Request(
    "http://localhost:5000/api/login",
    data=data,
    headers={"Content-Type": "application/json"},
    method="POST"
)
try:
    with urllib.request.urlopen(req, timeout=5) as resp:
        body = resp.read().decode()
        print("Login SUCCESS:", body[:300])
except urllib.error.HTTPError as e:
    body = e.read().decode()
    print("Login FAILED (HTTP", e.code, "):", body)
except Exception as e:
    print("Login ERROR:", e)

# Test 3: Try a customer login
data2 = json.dumps({"email": "harshita.user@trustfix.com", "password": "User@123"}).encode()
req2 = urllib.request.Request(
    "http://localhost:5000/api/login",
    data=data2,
    headers={"Content-Type": "application/json"},
    method="POST"
)
try:
    with urllib.request.urlopen(req2, timeout=5) as resp:
        body = resp.read().decode()
        print("Customer Login SUCCESS:", body[:300])
except urllib.error.HTTPError as e:
    body = e.read().decode()
    print("Customer Login FAILED (HTTP", e.code, "):", body)
except Exception as e:
    print("Customer Login ERROR:", e)
