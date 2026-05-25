import requests

# Step 1: Login to get JWT and tenant ID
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

# Step 2: Get the tenant ID (default to first active tenant or admin's tenant)
# Let's call /api/v1/tenants to get the active tenant
tenants_url = "http://localhost:7777/api/v1/tenants"
headers = {
    "Authorization": f"Bearer {token}"
}
print("Retrieving tenants...")
try:
    tenants_resp = requests.get(tenants_url, headers=headers)
    print(f"Tenants status code: {tenants_resp.status_code}")
    print(f"Tenants body: {tenants_resp.text}")
    tenants_resp.raise_for_status()
    tenants = tenants_resp.json()
    
    # If the response is wrapped in a "data" field:
    if isinstance(tenants, dict) and "data" in tenants:
        tenants = tenants["data"]
    
    # Find the tenant ID
    tenant_id = tenants[0]["id"]
    print(f"Tenant ID: {tenant_id}")
except Exception as e:
    print(f"Failed to get tenants: {e}")
    exit(1)

# Step 3: Trigger swarm upload
upload_url = "http://localhost:7777/api/v1/swarm/upload"
headers["X-Tenant-ID"] = tenant_id

# Let's send a minimal payload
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

print("Triggering swarm upload...")
try:
    resp = requests.post(upload_url, json=payload, headers=headers)
    print(f"Response status code: {resp.status_code}")
    print(f"Response body: {resp.text}")
except Exception as e:
    print(f"Request failed: {e}")
