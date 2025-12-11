import asyncio
import os
import logging
from datetime import datetime, timedelta
from dotenv import load_dotenv
import requests
from tastytrade import Session, DXLinkStreamer
from tastytrade.dxfeed import Candle
import pandas as pd

# Load environment variables
load_dotenv()

USERNAME = os.getenv("TASTY_USERNAME")
PASSWORD = os.getenv("TASTY_PASSWORD")
ACCOUNT_ID = os.getenv("TASTY_ACCOUNT_ID")
SESSION_TOKEN = os.getenv("TASTY_SESSION_TOKEN")
REFRESH_TOKEN = os.getenv("TASTY_REFRESH_TOKEN")
CLIENT_ID = os.getenv("TASTY_CLIENT_ID")
CLIENT_SECRET = os.getenv("TASTY_CLIENT_SECRET")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("logs/historical_fetcher.log"),
        logging.StreamHandler()
    ]
)

DATA_DIR = "ml/data/raw"
os.makedirs(DATA_DIR, exist_ok=True)

# Symbols to track
SYMBOLS = ["SPY", "QQQ"] 

def get_new_session_token():
    """Exchange Refresh Token for new Session Token"""
    if not REFRESH_TOKEN or not CLIENT_ID or not CLIENT_SECRET:
        logging.error("Missing Refresh Token or Client Credentials")
        return None
        
    url = "https://api.tastyworks.com/oauth/token"
    payload = {
        "grant_type": "refresh_token",
        "refresh_token": REFRESH_TOKEN,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET
    }
    
    try:
        logging.info("Refreshing Session Token...")
        resp = requests.post(url, json=payload)
        if resp.status_code == 201 or resp.status_code == 200:
            data = resp.json()
            logging.info("Got fresh Session Token.")
            # The key might be 'access_token' or 'session_token' depending on the endpoint version/response
            # record_live_data uses 'access_token', let's check both
            return data.get('session_token') or data.get('access_token')
        else:
            logging.error(f"Failed to refresh token: {resp.status_code} - {resp.text}")
            return None
    except Exception as e:
        logging.error(f"Error refreshing token: {e}")
        return None

async def main():
    logging.info("Starting Historical Data Fetcher...")
    
    # 1. Get Session Token (Optional now, but good for verification)
    # session_token = get_new_session_token()
    
    # 2. Initialize Session
    # The SDK Session class automatically handles refreshing if we provide credentials.
    logging.info("Initializing Session with SDK...")
    session = Session(CLIENT_SECRET, REFRESH_TOKEN)
    session.proxy = None 
    
    # 3. Get Streamer Token
    # The SDK Session automatically fetches the streamer token during initialization/refresh.
    # We can verify it exists.
    if not session.streamer_token:
        logging.error("Session failed to obtain streamer token automatically.")
        return
    
    logging.info("Session initialized with streamer token.")

    # 4. Fetch Historical Candles
    # We will fetch 1-minute candles for the last 30 days (or whatever is available)
    start_time = datetime.now() - timedelta(days=30)
    
    logging.info(f"Fetching 1-minute candles starting from {start_time}")

    async with DXLinkStreamer(session) as streamer:
        # Subscribe to candles
        # Note: The SDK's subscribe_candle sends a subscription request.
        # The streamer will then receive Candle events.
        # We need to listen for them until we decide we're done (e.g. no new data for a while or we reach 'now')
        
        await streamer.subscribe_candle(SYMBOLS, "1m", start_time)
        
        logging.info("Subscribed to candles! Listening for data...")
        
        candle_buffer = []
        last_candle_time = datetime.now()
        
        try:
            # We'll listen for a bit. Since it's a stream replay, it might come in fast.
            # There isn't a clear "End of History" signal in the simple listen() loop 
            # unless we check for a specific flag or timeout.
            # We'll use a timeout approach: if no new candle for 5 seconds, assume backfill is done.
            
            while True:
                try:
                    # Use asyncio.wait_for to implement timeout
                    event = await asyncio.wait_for(streamer.get_event(Candle), timeout=5.0)
                    
                    row = {
                        "symbol": event.event_symbol,
                        "time": datetime.fromtimestamp(event.time / 1000.0),
                        "open": event.open,
                        "high": event.high,
                        "low": event.low,
                        "close": event.close,
                        "volume": event.volume,
                        "count": event.count,
                        "vwap": event.vwap,
                        "bidVolume": event.bid_volume,
                        "askVolume": event.ask_volume,
                        "impVolatility": event.imp_volatility,
                        "openInterest": event.open_interest
                    }
                    candle_buffer.append(row)
                    
                    if len(candle_buffer) % 1000 == 0:
                        logging.info(f"Collected {len(candle_buffer)} candles so far...")
                        
                except asyncio.TimeoutError:
                    logging.info("No new candles for 5 seconds. Assuming backfill complete.")
                    break
                    
        except Exception as e:
            logging.error(f"Stream error: {e}")
            
        # Save data
        if candle_buffer:
            df = pd.DataFrame(candle_buffer)
            # Clean symbol names
            df['symbol'] = df['symbol'].apply(lambda x: x.split('{')[0]) # Remove {=1m} suffix
            
            for symbol, group in df.groupby("symbol"):
                safe_sym = symbol.replace("/", "")
                filename = f"{DATA_DIR}/{safe_sym}_history_1m.csv"
                group.to_csv(filename, index=False)
                logging.info(f"Saved {len(group)} historical candles for {symbol} to {filename}")
        else:
            logging.warning("No historical candles received.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("Fetcher stopped by user.")
