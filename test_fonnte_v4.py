import requests

token = "TR68DoXaxHrDDsPcTuJp"
url = "https://api.fonnte.com/get-inbox"

# Test without Authorization header, only token in body
attempts = [
    ("Token only in body", {'token': token}),
    ("Token + Device", {'token': token, 'device': '6285788504311'}),
]

for label, data in attempts:
    res = requests.post(url, data=data)
    print(f"[{label}] Status: {res.status_code} | Res: {res.text}")
