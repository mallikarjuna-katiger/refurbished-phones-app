import csv
import requests

API_URL = "http://127.0.0.1:8000/phones/"
LOGIN_URL = "http://127.0.0.1:8000/auth/login"

# --- Step 1: Get token dynamically ---
login_payload = {
    "username": "admin",
    "password": "admin123"
}
login_headers = {"Content-Type": "application/json"}

response = requests.post(LOGIN_URL, headers=login_headers, json=login_payload)

if response.status_code != 200:
    print("Login failed:", response.status_code, response.text)
    exit()

token = response.json()["access_token"]
print("✅ Got new token:", token)

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json",
    "Accept": "application/json"
}

# --- Step 2: Import CSV ---
with open("sample_data.csv", newline='', encoding="utf-8") as csvfile:
    reader = csv.DictReader(csvfile)
    for row in reader:
        payload = {
            "brand": row["brand"],
            "model_name": row["model_name"],
            "condition": row["condition"],  # must be NEW, AS_NEW, GOOD, SCRAP
            "base_price": float(row["base_price"])
        }
        response = requests.post(API_URL, headers=headers, json=payload)
        print(response.status_code, response.json())
