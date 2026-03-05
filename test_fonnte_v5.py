import requests

token = "TR68DoXaxHrDDsPcTuJp"
headers = {'Authorization': token}
login_user = "6282281488763"
device_num = "085788504311"

variants = [
    # Variant 1: Query Params
    (f"https://api.fonnte.com/get-inbox?token={token}", {}, "GET"),
    (f"https://api.fonnte.com/get-inbox?token={token}", {}, "POST"),
    (f"https://api.fonnte.com/get-inbox?device={device_num}", {}, "POST"),
    
    # Variant 2: Different Body Keys
    ("https://api.fonnte.com/get-inbox", {'token': token, 'device': device_num}, "POST"),
    ("https://api.fonnte.com/get-inbox", {'token': token, 'username': login_user}, "POST"),
    ("https://api.fonnte.com/get-inbox", {'token': token, 'target': device_num}, "POST"),
    
    # Variant 3: Different Header formats
    ("https://api.fonnte.com/get-inbox", {'device': device_num}, "POST"),
]

print("--- Testing Fonnte Inbox Variants ---")
for url, data, method in variants:
    try:
        if method == "GET":
            res = requests.get(url, headers=headers, timeout=5)
        else:
            res = requests.post(url, headers=headers, data=data, timeout=5)
        print(f"{method} {url} | Body: {data} | Status: {res.status_code} | Res: {res.text[:150]}")
    except Exception as e:
        print(f"Error {url}: {e}")

# One more: try fetching ONLY the last messages
print("\n--- Testing 'messages' endpoint with type=inbox ---")
res = requests.post("https://api.fonnte.com/messages", headers=headers, data={'type': 'inbox'})
print(f"Messages (type=inbox): {res.text}")
