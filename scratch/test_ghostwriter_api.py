import requests

url = "http://localhost:3000/api/ghostwriter/complete"

# Test Case 1: Triggering local SPBE rule-based contextual continuation
prompt_1 = "Dinas Komunikasi, Informatika, Statistik dan Persandian Kabupaten Purbalingga dalam rangka"
print(f"Testing Prompt 1: '{prompt_1}'")
try:
    resp = requests.post(url, json={"text": prompt_1})
    print(f"Status Code: {resp.status_code}")
    print(f"Response: {resp.text}\n")
except Exception as e:
    print(f"Failed: {e}\n")

# Test Case 2: Triggering local Laptop IT rule-based contextual continuation
prompt_2 = "Untuk menunjang kelancaran operasional kerja ASN, kami mengajukan pengadaan Laptop IT"
print(f"Testing Prompt 2: '{prompt_2}'")
try:
    resp = requests.post(url, json={"text": prompt_2})
    print(f"Status Code: {resp.status_code}")
    print(f"Response: {resp.text}\n")
except Exception as e:
    print(f"Failed: {e}\n")

# Test Case 3: Triggering Gemini dynamic AI continuation
prompt_3 = "Dengan diterapkannya audit trace berbasis teknologi blockchain Sepolia, hal ini akan menjamin"
print(f"Testing Prompt 3: '{prompt_3}'")
try:
    resp = requests.post(url, json={"text": prompt_3})
    print(f"Status Code: {resp.status_code}")
    print(f"Response: {resp.text}\n")
except Exception as e:
    print(f"Failed: {e}\n")
