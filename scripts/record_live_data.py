import asyncio
import os
import logging
from datetime import datetime
from dotenv import load_dotenv
import requests
from tastytrade import Session, DXLinkStreamer
from tastytrade.dxfeed import Quote, Trade
from tastytrade.instruments import Future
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
        logging.FileHandler("logs/live_recorder.log"),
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
        resp = requests.post(url, data=payload)
        if resp.status_code == 200 or resp.status_code == 201:
            return resp.json().get("access_token")
        else:
            logging.error(f"Refresh failed: {resp.text}")
            return None
    except Exception as e:
        logging.error(f"Refresh error: {e}")
        return None

async def main():
    logging.info("Starting Live Data Recorder...")
    
    session = None
    
    # 1. Try to get a FRESH token immediately using the Refresh Token
    # This is safer than using a potentially stale SESSION_TOKEN from .env
    logging.info("Refreshing Session Token...")
    fresh_token = get_new_session_token()
    
    if fresh_token:
        logging.info("Got fresh Session Token.")
        try:
            # Manually construct Session
            session = Session.__new__(Session)
            session.session_token = fresh_token
            session.base_url = "https://api.tastyworks.com"
            session.is_test = False
            session.proxy = None # Fix for AttributeError
            
            # 1. Test Token with a basic read endpoint
            headers = {"Authorization": f"Bearer {fresh_token}"}
            test_resp = requests.get(f"{session.base_url}/customers/me", headers=headers)
            if test_resp.status_code == 200:
                logging.info("Token verified: Read access confirmed.")
            else:
                logging.error(f"Token Read Check Failed: {test_resp.status_code} - {test_resp.text}")

            # 2. Fetch Streamer Token
            # Try fetching with explicit headers for OAuth
            # Note: For OAuth, the endpoint might be different or require specific handling.
            # The standard endpoint is /quote-streamer-tokens
            # But sometimes for OAuth it's /api-quote-tokens
            
            # Let's try the standard one first
            resp = requests.get(f"{session.base_url}/quote-streamer-tokens", headers=headers)
            
            if resp.status_code == 200:
                data = resp.json()['data']
                session.streamer_token = data['token']
                session.dxlink_url = data['dxlink-url']
                session.level = data['level']
                logging.info("Successfully initialized session with Fresh Token.")
            elif resp.status_code == 403 or resp.status_code == 401:
                 # Fallback: Try /api-quote-tokens (sometimes used for different auth types)
                logging.warning(f"Standard streamer token failed ({resp.status_code}), trying /api-quote-tokens...")
                resp = requests.get(f"{session.base_url}/api-quote-tokens", headers=headers)
                if resp.status_code == 200:
                    data = resp.json()['data']
                    session.streamer_token = data['token']
                    session.dxlink_url = data['dxlink-url']
                    session.level = data['level']
                    logging.info("Successfully initialized session with Fresh Token (Alt Endpoint).")
                else:
                    logging.error(f"Failed to get streamer token (Alt): {resp.status_code} - {resp.text}")
                    session = None
            else:
                logging.error(f"Failed to get streamer token: {resp.status_code} - {resp.text}")
                session = None
        except Exception as e:
            logging.error(f"Error hydrating session: {e}")
            session = None

    if not session:
        logging.error("Could not create valid session. Check Refresh Token.")
        return

    # Resolve symbols to DXFeed format if needed
    subs_list = []
    
    # Simple logic to handle futures vs equities
    for sym in SYMBOLS:
        if sym.startswith("/"):
            # It's a future, let's find the active contract
            # This is a simplification. In a real app, you'd want specific expiration logic.
            # For /BTC, we want the front month.
            product_code = sym[1:] # remove /
            try:
                # Fetch future chain to find current active contract
                # This part can be tricky, for now let's try to subscribe to the product code directly 
                # or use a known active symbol if possible.
                # DXFeed often uses /BTC:XCME for example.
                # Let's try to get the stream symbol from the SDK helper if available, 
                # otherwise we might need to look up the specific contract symbol (e.g. /BTCF4)
                
                # Attempt to find the active future contract
                # This is a placeholder for robust future symbol resolution
                # For now, let's assume the user might need to provide the specific contract like /BTCF24
                # But let's try the continuous contract or just the root if allowed.
                subs_list.append(sym) 
            except Exception as e:
                logging.error(f"Error resolving future {sym}: {e}")
        else:
            subs_list.append(sym)

    logging.info(f"Subscribing to: {subs_list}")

    # Initialize Streamer
    async with DXLinkStreamer(session) as streamer:
        await streamer.subscribe(Quote, subs_list)
        await streamer.subscribe(Trade, subs_list)
        
        logging.info("Subscribed! Listening for data...")
        
        # Buffer to hold incoming data before saving
        data_buffer = []
        last_save_time = datetime.now()
        
        # Create a queue for our unified events
        event_queue = asyncio.Queue()

        async def pipe_events(event_type):
            async for event in streamer.listen(event_type):
                await event_queue.put(event)

        # Start background tasks to pipe data
        tasks = [
            asyncio.create_task(pipe_events(Quote)),
            asyncio.create_task(pipe_events(Trade))
        ]
        
        try:
            while True:
                event = await event_queue.get()
                
                # Process event
                now = datetime.now()
                
                row = {
                    "timestamp": now,
                    "symbol": event.event_symbol,
                    "type": "quote" if isinstance(event, Quote) else "trade",
                }
                
                if isinstance(event, Quote):
                    row["bidPrice"] = event.bid_price
                    row["askPrice"] = event.ask_price
                    row["bidSize"] = event.bid_size
                    row["askSize"] = event.ask_size
                elif isinstance(event, Trade):
                    row["price"] = event.price
                    row["size"] = event.size
                    row["dayVolume"] = event.day_volume
                    
                data_buffer.append(row)
                
                # Save every 1 minute or 1000 records
                if (now - last_save_time).total_seconds() > 60 or len(data_buffer) > 1000:
                    save_buffer(data_buffer)
                    data_buffer = []
                    last_save_time = now
                        
        except Exception as e:
            logging.error(f"Stream error: {e}")
            # Save remaining data
            if data_buffer:
                save_buffer(data_buffer)

def save_buffer(buffer):
    if not buffer:
        return
        
    df = pd.DataFrame(buffer)
    
    # Append to daily CSV file per symbol
    # We group by symbol to save to separate files
    for symbol, group in df.groupby("symbol"):
        # Clean symbol for filename (remove / for futures)
        safe_sym = symbol.replace("/", "")
        date_str = datetime.now().strftime("%Y-%m-%d")
        filename = f"{DATA_DIR}/{safe_sym}_live_{date_str}.csv"
        
        # Check if file exists to write header
        header = not os.path.exists(filename)
        
        group.to_csv(filename, mode='a', header=header, index=False)
        logging.info(f"Saved {len(group)} records for {symbol} to {filename}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("Recorder stopped by user.")
