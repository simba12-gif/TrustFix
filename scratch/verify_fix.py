import requests
import json

BASE_URL = "/api"


def test_suspend_flow():
    # 1. Get a provider ID
    resp = requests.get(f"{BASE_URL}/admin/providers")
    providers = resp.json()
    if not providers:
        print("No providers found to test.")
        return

    provider = providers[0]
    pid = provider["provider_id"]
    print(
        f"Testing with Provider ID: {pid}, Name: {provider['providerName']}, Current Status: {provider['status']}"
    )

    # 2. Suspend them
    print("Suspending provider...")
    resp = requests.put(
        f"{BASE_URL}/admin/providers/{pid}/status", json={"status": "Suspended"}
    )
    print(f"Suspend Response: {resp.status_code}, {resp.json()}")

    # 3. Verify status in admin list
    resp = requests.get(f"{BASE_URL}/admin/providers")
    providers = resp.json()
    updated_provider = next(p for p in providers if p["provider_id"] == pid)
    print(f"Status in admin list: {updated_provider['status']}")

    # 4. Verify they are NOT in customer list
    resp = requests.get(f"{BASE_URL}/providers")
    services = resp.json().get("services", [])
    in_customer_list = any(s["provider_id"] == pid for s in services)
    print(f"In customer search results: {in_customer_list}")

    # 5. Try login check (mock login by calling get-user-profile which I updated)
    # Since I don't have the password, I'll call the user profile endpoint directly
    uid = provider["user_id"]
    resp = requests.get(f"{BASE_URL}/user/{uid}")
    print(f"Profile check response (should be 403): {resp.status_code}, {resp.json()}")

    # 6. Unsuspend them
    print("Unsuspending provider...")
    resp = requests.put(
        f"{BASE_URL}/admin/providers/{pid}/status", json={"status": "Approved"}
    )
    print(f"Unsuspend Response: {resp.status_code}, {resp.json()}")

    # 7. Verify they are BACK in customer list
    resp = requests.get(f"{BASE_URL}/providers")
    services = resp.json().get("services", [])
    in_customer_list = any(s["provider_id"] == pid for s in services)
    print(f"In customer search results after restore: {in_customer_list}")

    # 8. Verify login check works again
    resp = requests.get(f"{BASE_URL}/user/{uid}")
    print(f"Profile check response after restore (should be 200): {resp.status_code}")


if __name__ == "__main__":
    test_suspend_flow()
