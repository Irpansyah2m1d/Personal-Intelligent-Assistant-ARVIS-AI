import requests

token = "TR68DoXaxHrDDsPcTuJp"
headers = {'Authorization': token}
login_user = "6282281488763"
device_num = "6285788504311"

endpoints = [
    "https://api.fonnte.com/get-inbox",
    "https://api.fonnte.com/inbox"
]

params_to_test = [
    {},
    {'device': device_num},
    {'device': device_num[2:]}, # 0857...
    {'username': login_user},
    {'token': token},
    {'device': device_num, 'token': token},
]

print("--- Deep Test Fonnte Inbox API ---")
for url in endpoints:
    for params in params_to_test:
        try:
            # Test POST with Form Data
            res = requests.post(url, headers=headers, data=params, timeout=5)
            print(f"POST {url} | Params: {params} | Status: {res.status_code} | Res: {res.text[:100]}")
            
            # Test POST with JSON
            res_json = requests.post(url, headers=headers, json=params, timeout=5)
            # print(f"POST {url} (JSON) | Params: {params} | Status: {res_json.status_code} | Res: {res_json.text[:100]}")

        except Exception as e:
            print(f"Error {url} with {params}: {e}")
