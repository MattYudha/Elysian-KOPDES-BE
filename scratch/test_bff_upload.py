import requests

# Step 1: Login to get JWT and tenant ID from Go backend
login_url = "http://localhost:7777/api/v1/auth/login"
login_payload = {
    "email": "admin@gmail.com",
    "password": "82471129Qwe!"
}

print("Logging in...")
try:
    login_resp = requests.post(login_url, json=login_payload)
    login_resp.raise_for_status()
    login_data = login_resp.json()["data"]
    token = login_data["access_token"]
    print("Login successful! Token acquired.")
except Exception as e:
    print(f"Login failed: {e}")
    exit(1)

# Step 2: Get active tenants to pick one
tenants_url = "http://localhost:7777/api/v1/tenants"
headers = {"Authorization": f"Bearer {token}"}
print("Retrieving tenants...")
try:
    tenants_resp = requests.get(tenants_url, headers=headers)
    tenants_resp.raise_for_status()
    tenants = tenants_resp.json()["data"]
    tenant_id = tenants[0]["id"]
    print(f"Tenant ID: {tenant_id}")
except Exception as e:
    print(f"Failed to get tenants: {e}")
    exit(1)

# Step 3: Trigger swarm upload through the BFF Proxy (Next.js server on port 3000)
bff_upload_url = "http://localhost:3000/api/proxy/swarm/upload"

# Prepare cookies since BFF reads access_token and tenant_id from cookies
cookies = {
    "access_token": token,
    "tenant_id": tenant_id
}

# Payload
payload = {
    "document_id": "draft-1",
    "items": [
        {
            "name": "Laptop IT",
            "qty": 8,
            "max_price": 24500000,
            "requested_price": 24500000,
            "justification": "Dibutuhkan bagi staf teknis bidang persandian"
        }
    ]
}

print("Triggering swarm upload via Next.js BFF proxy...")
try:
    resp = requests.post(bff_upload_url, json=payload, cookies=cookies)
    print(f"BFF Response status code: {resp.status_code}")
    print(f"BFF Response headers: {dict(resp.headers)}")
    print(f"BFF Response body: {resp.text}")
except Exception as e:
    print(f"BFF Request failed: {e}")
