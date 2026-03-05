import requests

token = "TR68DoXaxHrDDsPcTuJp"
headers = {'Authorization': token}
url = "https://api.fonnte.com/get-inbox"

# Common parameter names in Fonnte
params_list = [
    {'token': token},
    {'username': '082281488763'},
    {'username': '6282281488763'},
    {'device': '085788504311'},
    {'device': '6285788504311'},
    {'target': '085788504311'},
]

print("--- Testing get-inbox Body ---")
for p in params_list:
    r = requests.post(url, headers=headers, data=p)
    print(f"Data: {p} | Res: {r.text}")

# Try with only token in body, no header
print("\n--- Testing get-inbox (Token Only in Body) ---")
for p in params_list:
    r = requests.post(url, data=p)
    print(f"Data: {p} | Res: {r.text}")
