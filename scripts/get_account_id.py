import requests
import getpass
import json

API_URL = "https://api.tastyworks.com" # Live environment

def get_account_id():
    print("--- Tastytrade Account ID Finder ---")
    username = input("Username: ")
    password = getpass.getpass("Password: ")

    # 1. Login to get session token
    session_url = f"{API_URL}/sessions"
    payload = {"login": username, "password": password}
    
    try:
        resp = requests.post(session_url, json=payload)
        resp.raise_for_status()
        data = resp.json()
        session_token = data['data']['session-token']
        user_email = data['data']['user']['email']
        print(f"\nLogged in as: {user_email}")
    except Exception as e:
        print(f"\nError logging in: {e}")
        return

    # 2. Fetch Accounts
    accounts_url = f"{API_URL}/customers/me/accounts"
    headers = {"Authorization": session_token}
    
    try:
        resp = requests.get(accounts_url, headers=headers)
        resp.raise_for_status()
        accounts_data = resp.json()['data']['items']
        
        print("\n--- Available Accounts ---")
        for acc in accounts_data:
            a_id = acc['account']['account-number']
            nickname = acc['account'].get('nickname', 'No Nickname')
            margin = acc['account']['margin-or-cash']
            print(f"ID: {a_id} | Type: {margin} | Nickname: {nickname}")
            
        print("\nCopy the ID you want to use into your .env file.")
        
    except Exception as e:
        print(f"Error fetching accounts: {e}")

if __name__ == "__main__":
    get_account_id()
