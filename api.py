import requests
import webbrowser

BASE_URL = "http://127.0.0.1:5000"

def create_payment(user_id, package_id):
    try:
        res = requests.post(
            f"{BASE_URL}/create-payment",
            json={
                "user_id": user_id,
                "package_id": package_id
            },
            timeout=10
        )
        return res.json()
    except Exception as e:
        print("API ERROR:", e)
        return None
