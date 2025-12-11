import os
import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta

DATA_DIR = os.path.join(os.path.dirname(__file__), "raw")

class DataManager:
    def __init__(self, data_dir=DATA_DIR):
        self.data_dir = data_dir
        os.makedirs(self.data_dir, exist_ok=True)

    def get_file_path(self, symbol, interval):
        return os.path.join(self.data_dir, f"{symbol}_{interval}.parquet")

    def load_data(self, symbol, interval):
        """Load existing data for a symbol."""
        file_path = self.get_file_path(symbol, interval)
        if os.path.exists(file_path):
            return pd.read_parquet(file_path)
        return pd.DataFrame()

    def save_data(self, df, symbol, interval):
        """Save data to parquet."""
        file_path = self.get_file_path(symbol, interval)
        # Ensure index is unique and sorted
        df = df[~df.index.duplicated(keep='last')]
        df = df.sort_index()
        df.to_parquet(file_path)
        print(f"Saved {len(df)} rows to {file_path}")

    def fetch_data(self, symbol, interval="1d", start_date=None, end_date=None):
        """
        Fetch data from Yahoo Finance.
        interval: 1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo
        """
        print(f"Fetching {symbol} ({interval}) from {start_date} to {end_date}...")
        
        # yfinance download
        df = yf.download(
            tickers=symbol,
            interval=interval,
            start=start_date,
            end=end_date,
            progress=False,
            multi_level_index=False 
        )
        
        if df.empty:
            print(f"Warning: No data found for {symbol}")
            return df

        # Clean up columns if needed (yfinance sometimes returns MultiIndex columns)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
            
        # Ensure standard columns
        required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
        available_cols = [c for c in required_cols if c in df.columns]
        df = df[available_cols]
        
        return df

    def update_symbol(self, symbol, interval="1d"):
        """
        Update local data for a symbol. 
        Fetches only what is missing since the last timestamp.
        """
        existing_df = self.load_data(symbol, interval)
        
        start_date = None
        if not existing_df.empty:
            last_timestamp = existing_df.index[-1]
            # Start from the next period
            start_date = last_timestamp + timedelta(minutes=1) # approximate
            print(f"Found existing data for {symbol}. Last timestamp: {last_timestamp}")
        else:
            # Default start dates if no data exists
            if interval == "1m":
                start_date = datetime.now() - timedelta(days=7) # yfinance limit for 1m
            else:
                start_date = datetime.now() - timedelta(days=365*5) # 5 years for daily
        
        # Convert to string for yfinance if it's a timestamp
        if isinstance(start_date, pd.Timestamp) or isinstance(start_date, datetime):
            start_date = start_date.strftime('%Y-%m-%d')

        new_df = self.fetch_data(symbol, interval, start_date=start_date)
        
        if not new_df.empty:
            if not existing_df.empty:
                combined_df = pd.concat([existing_df, new_df])
            else:
                combined_df = new_df
            
            self.save_data(combined_df, symbol, interval)
        else:
            print(f"No new data to append for {symbol}.")

    def validate_data(self, symbol, interval):
        """
        Check for gaps or issues in the data.
        """
        df = self.load_data(symbol, interval)
        if df.empty:
            print(f"No data to validate for {symbol}")
            return

        print(f"--- Validation Report: {symbol} ({interval}) ---")
        print(f"Range: {df.index[0]} to {df.index[-1]}")
        print(f"Total Rows: {len(df)}")
        
        # Check for duplicates
        dupes = df.index.duplicated().sum()
        if dupes > 0:
            print(f"WARNING: Found {dupes} duplicate timestamps.")
        else:
            print("No duplicates found.")
            
        # Check for gaps (heuristic)
        # Calculate time differences
        time_diffs = df.index.to_series().diff()
        
        # Expected diff
        if interval == "1d":
            expected = timedelta(days=1)
        elif interval == "1m":
            expected = timedelta(minutes=1)
        else:
            expected = None # TODO: parse other intervals
            
        if expected:
            # We look for gaps significantly larger than expected (ignoring weekends/market close for now is hard without a calendar)
            # Just showing stats
            print(f"Time diff stats:\n{time_diffs.describe()}")

    def peek_data(self, symbol, interval, rows=5):
        """
        Print the first and last N rows of the data.
        """
        df = self.load_data(symbol, interval)
        if df.empty:
            print(f"No data found for {symbol} ({interval})")
            return

        print(f"--- Data Peek: {symbol} ({interval}) ---")
        print(f"Total Rows: {len(df)}")
        print("\nFirst 5 rows:")
        print(df.head(rows))
        print("\nLast 5 rows:")
        print(df.tail(rows))

    def export_to_csv(self, symbol, interval):
        """
        Export parquet file to CSV.
        """
        df = self.load_data(symbol, interval)
        if df.empty:
            print(f"No data found for {symbol} ({interval})")
            return

        csv_path = self.get_file_path(symbol, interval).replace(".parquet", ".csv")
        df.to_csv(csv_path)
        print(f"Exported {symbol} ({interval}) to {csv_path}")

if __name__ == "__main__":
    # Test run
    dm = DataManager()
    dm.update_symbol("AAPL", "1d")
    dm.validate_data("AAPL", "1d")
