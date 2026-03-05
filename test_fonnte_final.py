import requests

token = "TR68DoXaxHrDDsPcTuJp"
headers = {'Authorization': token}
login_user = "6282281488763"
device_num = "6285788504311"

url = "https://api.fonnte.com/get-inbox"

attempts = [
    ("No Body", {}),
    ("Token in Body", {'token': token}),
    ("Device in Body", {'device': device_num}),
    ("Username in Body", {'username': login_user}),
    ("Device + Token", {'device': device_num, 'token': token}),
    ("Username + Token", {'username': login_user, 'token': token}),
]

print(f"--- Testing {url} ---")
for label, data in attempts:
    try:
        res = requests.post(url, headers=headers, data=data, timeout=5)
        print(f"[{label}] Status: {res.status_code} | Response: {res.text}")
    except Exception as e:
        print(f"[{label}] Error: {e}")
