import argparse
import os
from envs.trading_env import TradingEnv

def main():
    """
    Stub for backtesting script.
    
    Intended workflow:
    1. Load a trained model/policy.
    2. Initialize the TradingEnv with test data.
    3. Run the agent through the environment.
    4. Record trades, equity curve, and metrics.
    5. Generate a report.
    """
    parser = argparse.ArgumentParser(description="Backtest a trading model.")
    parser.add_argument("--model", type=str, default="ml/models/policy_latest.pt", help="Path to model file")
    parser.add_argument("--data", type=str, help="Path to test data")
    args = parser.parse_args()

    print(f"Starting backtest with model: {args.model}")
    
    env = TradingEnv()
    obs = env.reset()
    
    # Placeholder for backtest loop
    print("Running backtest...")
    
    print("Backtest complete.")

if __name__ == "__main__":
    main()
