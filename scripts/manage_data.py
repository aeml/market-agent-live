import argparse
import sys
import os

# Add project root to path to import ml modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from ml.data.manager import DataManager

def main():
    parser = argparse.ArgumentParser(description="Manage historical market data.")
    parser.add_argument("action", choices=["update", "validate", "list", "view", "export"], help="Action to perform")
    # Added Crypto (BTC-USD), Gold (GC=F), Forex (EURUSD=X, JPY=X)
    parser.add_argument("--symbols", type=str, default="SPY,QQQ,IWM,AAPL,MSFT,NVDA,AMD,TSLA,BTC-USD,GC=F,EURUSD=X,JPY=X", help="Comma-separated list of symbols")
    parser.add_argument("--interval", type=str, default="1d", help="Data interval (1m, 1h, 1d)")
    
    args = parser.parse_args()
    
    dm = DataManager()
    symbols = [s.strip() for s in args.symbols.split(",")]
    
    if args.action == "update":
        print(f"Updating data for {len(symbols)} symbols. Interval: {args.interval}")
        for symbol in symbols:
            try:
                dm.update_symbol(symbol, args.interval)
            except Exception as e:
                print(f"Error updating {symbol}: {e}")
                
    elif args.action == "validate":
        for symbol in symbols:
            dm.validate_data(symbol, args.interval)
            
    elif args.action == "list":
        print(f"Data directory: {dm.data_dir}")
        files = os.listdir(dm.data_dir)
        for f in files:
            print(f" - {f}")

    elif args.action == "view":
        for symbol in symbols:
            dm.peek_data(symbol, args.interval)

    elif args.action == "export":
        for symbol in symbols:
            dm.export_to_csv(symbol, args.interval)

if __name__ == "__main__":
    main()
