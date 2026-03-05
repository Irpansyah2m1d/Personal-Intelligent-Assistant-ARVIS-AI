import requests

token = "TR68DoXaxHrDDsPcTuJp"

endpoints = [
    "https://api.fonnte.com/get-inbox",
    "https://api.fonnte.com/get-messages"
]

print("--- Testing Fonnte Endpoints (Token in Body) ---")
for url in endpoints:
    try:
        payload = {'token': token}
        res = requests.post(url, data=payload, timeout=5)
        print(f"POST {url}: {res.status_code} - {res.text[:200]}")

    except Exception as e:
        print(f"Error {url}: {e}")
