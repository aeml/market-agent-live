from tastytrade import Session
import os
from dotenv import load_dotenv

load_dotenv()

USERNAME = os.getenv("TASTY_USERNAME")
PASSWORD = os.getenv("TASTY_PASSWORD")

try:
    print("Initializing SDK Session...")
    session = Session(USERNAME, PASSWORD)
    print("Session initialized successfully.")
    print(f"Token: {session.session_token[:10]}...")
    print(f"Streamer Token: {session.streamer_token}") # Check if this exists
except Exception as e:
    print(f"SDK Session Error: {e}")
