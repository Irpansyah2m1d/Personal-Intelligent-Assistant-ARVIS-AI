import requests

token = "TR68DoXaxHrDDsPcTuJp"

print("--- Testing Fonnte Header Variant ---")
url = "https://api.fonnte.com/get-inbox"
h1 = {'Authorization': token}
h2 = {'token': token}

res1 = requests.post(url, headers=h1)
print(f"Auth Header: {res1.text}")

res2 = requests.post(url, headers=h2)
print(f"Token Header: {res2.text}")

# Specific param: device_id?
# Some endpoints need 'device' parameter
res3 = requests.post(url, headers=h1, data={'device': '0'}) # '0' is usually default
print(f"Device 0: {res3.text}")
