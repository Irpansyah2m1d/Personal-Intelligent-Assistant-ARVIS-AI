import requests

token = "TR68DoXaxHrDDsPcTuJp"
headers = {'Authorization': token}
# Formats to try
u1 = "082281488763"
u2 = "6282281488763"
d1 = "085788504311"
d2 = "6285788504311"

urls = [
    "https://api.fonnte.com/get-inbox",
    "https://api.fonnte.com/inbox",
    "https://api.fonnte.com/get-messages"
]

combos = [
    {'username': u1},
    {'username': u2},
    {'device': d1},
    {'device': d2},
    {'username': u1, 'device': d1},
    {'username': u2, 'device': d2},
    {'token': token},
    {'username': u1, 'token': token},
    {'username': u2, 'token': token},
]

print("--- Bruteforce Fonnte ---")
for url in urls:
    for data in combos:
        try:
            res = requests.post(url, headers=headers, data=data, timeout=5)
            if "unknown user" not in res.text and "invalid/empty" not in res.text and "Cannot POST" not in res.text:
                print(f"SUCCESS? {url} | {data} | {res.text[:200]}")
            else:
                # Still log the specific reason if it's not a generic 404
                if "Cannot POST" not in res.text:
                    print(f"FAIL {url} | {data} | {res.text[:100]}")
        except: pass
