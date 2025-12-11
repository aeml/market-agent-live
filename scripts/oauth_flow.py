import os
import requests
import urllib.parse
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv("TASTY_CLIENT_ID")
CLIENT_SECRET = os.getenv("TASTY_CLIENT_SECRET")
REDIRECT_URI = os.getenv("TASTY_REDIRECT_URI")

BASE_URL = "https://api.tastyworks.com"

def run_oauth_flow():
    if not CLIENT_ID or not CLIENT_SECRET:
        print("Error: TASTY_CLIENT_ID or TASTY_CLIENT_SECRET not set in .env")
        return

    # 1. Generate Authorization URL
    # Note: Tastytrade scopes are space-separated.
    # 'stream' might not be a valid public scope name, or it might be included in 'read'.
    # Let's try 'read-stream' or just stick to standard ones and debug the endpoint.
    # Actually, for DXLink, 'read' should be enough for quotes, but maybe 'market-data' is needed?
    # Let's try requesting ALL known scopes just in case.
    params = {
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "response_type": "code",
        "scope": "read trade openid" 
    }
    auth_url = f"{BASE_URL}/oauth/authorize?{urllib.parse.urlencode(params)}"
    
    print("\n--- Tastytrade OAuth Login ---")
    print("1. Please visit this URL in your browser:")
    print(f"\n{auth_url}\n")
    print("2. Log in and approve the application.")
    print("3. You will be redirected to your Redirect URI (e.g., localhost).")
    print("4. Copy the full URL you were redirected to (or just the 'code' parameter).")
    
    redirected_url = input("\nPaste the redirected URL here: ").strip()
    
    # Extract code
    if "code=" in redirected_url:
        code = redirected_url.split("code=")[1].split("&")[0]
    else:
        code = redirected_url
        
    print(f"\nUsing code: {code}")
    
    # 5. Exchange code for token
    token_url = f"{BASE_URL}/oauth/token"
    payload = {
        "grant_type": "authorization_code",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "code": code,
        "redirect_uri": REDIRECT_URI
    }
    
    print("Exchanging code for token...")
    resp = requests.post(token_url, data=payload)
    
    if resp.status_code == 201 or resp.status_code == 200:
        data = resp.json()
        access_token = data.get("access_token")
        refresh_token = data.get("refresh_token")
        
        print("\nSUCCESS!")
        print(f"Access Token: {access_token[:10]}...")
        print(f"Refresh Token: {refresh_token[:10]}...")
        
        # Save to .env or a separate token file?
        # For now, let's print instructions to update .env
        print("\n--- ACTION REQUIRED ---")
        print("Please update your .env file with these tokens:")
        print(f"TASTY_SESSION_TOKEN={access_token}")
        print(f"TASTY_REFRESH_TOKEN={refresh_token}")
        
        # Also save to a file for the script to read easily
        with open(".tasty_tokens", "w") as f:
            f.write(f"TASTY_SESSION_TOKEN={access_token}\n")
            f.write(f"TASTY_REFRESH_TOKEN={refresh_token}\n")
        print("Tokens also saved to .tasty_tokens")
        
    else:
        print("FAILED to get token.")
        print(resp.status_code)
        print(resp.text)

if __name__ == "__main__":
    run_oauth_flow()
