import requests

token = "TR68DoXaxHrDDsPcTuJp"
headers = {'Authorization': token}

endpoints = [
    "https://api.fonnte.com/get-inbox",
    "https://api.fonnte.com/get-messages",
    "https://api.fonnte.com/inbox",
    "https://api.fonnte.com/message-history"
]

print("--- Testing Fonnte Endpoints ---")
for url in endpoints:
    try:
        # Try POST without body
        res = requests.post(url, headers=headers, timeout=5)
        print(f"POST {url}: {res.status_code} - {res.text[:100]}")
        
        # Try POST with empty JSON
        res = requests.post(url, headers=headers, json={}, timeout=5)
        print(f"POST {url} (JSON): {res.status_code} - {res.text[:100]}")

    except Exception as e:
        print(f"Error {url}: {e}")
