import json
import os
import random
from datetime import datetime, timedelta

def main():
    """
    Aggregates logs into JSON files for the dashboard.
    """
    print("Updating dashboard data...")
    
    docs_data_dir = os.path.join("docs", "data")
    os.makedirs(docs_data_dir, exist_ok=True)
    
    # 1. Generate Summary
    summary = {
        "total_equity": 10500.0,
        "daily_pnl": 150.0,
        "win_rate": 0.65,
        "last_updated": datetime.now().isoformat()
    }
    
    with open(os.path.join(docs_data_dir, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
        
    # 2. Generate History (Equity Curve)
    history = []
    base_equity = 10000.0
    for i in range(30):
        date = (datetime.now() - timedelta(days=30-i)).strftime("%Y-%m-%d")
        base_equity += random.uniform(-100, 150)
        history.append({"date": date, "equity": base_equity})
        
    with open(os.path.join(docs_data_dir, "history.json"), "w") as f:
        json.dump(history, f, indent=2)
        
    # 3. Generate Recent Trades
    trades = []
    for i in range(5):
        trades.append({
            "id": i,
            "symbol": "AAPL",
            "side": "buy" if random.random() > 0.5 else "sell",
            "price": round(random.uniform(140, 160), 2),
            "quantity": random.randint(1, 10),
            "timestamp": datetime.now().isoformat()
        })
        
    with open(os.path.join(docs_data_dir, "trades_last_day.json"), "w") as f:
        json.dump(trades, f, indent=2)
        
    print("Dashboard data updated.")

if __name__ == "__main__":
    main()
