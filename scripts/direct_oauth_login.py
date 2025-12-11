import os
import requests
from dotenv import load_dotenv

load_dotenv()

# Credentials from .env
USERNAME = os.getenv("TASTY_USERNAME")
PASSWORD = os.getenv("TASTY_PASSWORD")
CLIENT_ID = os.getenv("TASTY_CLIENT_ID")
CLIENT_SECRET = os.getenv("TASTY_CLIENT_SECRET")

BASE_URL = "https://api.tastyworks.com"

def login_with_password_grant():
    print("Attempting Direct OAuth Login (Password Grant)...")
    
    if not all([USERNAME, PASSWORD, CLIENT_ID, CLIENT_SECRET]):
        print("Error: Missing credentials. Ensure TASTY_USERNAME, TASTY_PASSWORD, TASTY_CLIENT_ID, and TASTY_CLIENT_SECRET are set in .env")
        return

    token_url = f"{BASE_URL}/oauth/token"
    
    # Payload for Resource Owner Password Credentials Grant
    payload = {
        "grant_type": "password",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "username": USERNAME,
        "password": PASSWORD,
        "scope": "read trade openid" # Requesting all needed scopes
    }
    
    try:
        resp = requests.post(token_url, data=payload)
        
        print(f"Status Code: {resp.status_code}")
        
        if resp.status_code == 201 or resp.status_code == 200:
            data = resp.json()
            access_token = data.get("access_token")
            refresh_token = data.get("refresh_token")
            
            print("\nSUCCESS! Direct login worked.")
            print(f"Access Token: {access_token[:10]}...")
            
            # Update .env file programmatically to save the user effort
            update_env_file(access_token)
            
        else:
            print("Login Failed.")
            print(f"Response: {resp.text}")
            print("\nNote: If this fails with 'unauthorized_client' or similar, Tastytrade might not allow Password Grant for this Client ID type.")
            
    except Exception as e:
        print(f"Request Error: {e}")

def update_env_file(token):
    env_path = ".env"
    
    # Read existing lines
    with open(env_path, "r") as f:
        lines = f.readlines()
        
    # Prepare new line
    new_line = f"TASTY_SESSION_TOKEN={token}\n"
    
    # Check if key exists
    key_found = False
    new_lines = []
    for line in lines:
        if line.startswith("TASTY_SESSION_TOKEN="):
            new_lines.append(new_line)
            key_found = True
        else:
            new_lines.append(line)
            
    if not key_found:
        new_lines.append(new_line)
        
    # Write back
    with open(env_path, "w") as f:
        f.writelines(new_lines)
    
    print(f"Updated {env_path} with new Session Token.")

if __name__ == "__main__":
    login_with_password_grant()
