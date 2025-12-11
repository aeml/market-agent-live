import os
import requests
from dotenv import load_dotenv

load_dotenv()

REFRESH_TOKEN = os.getenv("TASTY_REFRESH_TOKEN")
CLIENT_ID = os.getenv("TASTY_CLIENT_ID")
CLIENT_SECRET = os.getenv("TASTY_CLIENT_SECRET")

def test_refresh():
    if not REFRESH_TOKEN:
        print("Error: TASTY_REFRESH_TOKEN not found in .env")
        return

    print(f"Testing Refresh with token: {REFRESH_TOKEN[:10]}...")
    
    # Tastytrade OAuth Token Endpoint
    url = "https://api.tastyworks.com/oauth/token"
    
    payload = {
        "grant_type": "refresh_token",
        "refresh_token": REFRESH_TOKEN,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET
    }
    
    try:
        resp = requests.post(url, data=payload)
        print(f"Status: {resp.status_code}")
        
        if resp.status_code == 200 or resp.status_code == 201:
            data = resp.json()
            new_access_token = data.get("access_token")
            print("SUCCESS! Got new Access Token.")
            print(f"New Access Token: {new_access_token[:10]}...")
            return new_access_token
        else:
            print("Refresh Failed.")
            print(resp.text)
            return None
            
    except Exception as e:
        print(f"Error: {e}")
        return None

if __name__ == "__main__":
    test_refresh()
