import os
import requests
from dotenv import load_dotenv

load_dotenv()

USERNAME = os.getenv("TASTY_USERNAME")
PASSWORD = os.getenv("TASTY_PASSWORD")

def verify_login():
    print(f"Attempting login for user: {USERNAME}")
    
    url = "https://api.tastyworks.com/sessions"
    payload = {"login": USERNAME, "password": PASSWORD}
    
    resp = requests.post(url, json=payload)
    
    print(f"Status Code: {resp.status_code}")
    if resp.status_code == 201:
        data = resp.json()
        print("Login Successful!")
        session_token = data['data']['session-token']
        print(f"Session Token: {session_token[:10]}...")
        
        # Try to get quote token
        print("Fetching Quote Token...")
        headers = {"Authorization": session_token}
        q_resp = requests.get("https://api.tastyworks.com/api-quote-tokens", headers=headers)
        print(f"Quote Token Status: {q_resp.status_code}")
        if q_resp.status_code == 200:
            print("Quote Token Success!")
            print(q_resp.json())
        else:
            print("Quote Token Failed!")
            print(q_resp.text)
            
    else:
        print("Login Failed!")
        print(resp.text)

if __name__ == "__main__":
    verify_login()
