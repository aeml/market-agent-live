# market-agent-live

## Overview

A full-stack ML + RL trading agent that trains offline using Python, runs a paper/live trading engine in Go, and publishes daily performance and trades to a static GitHub Pages dashboard built with vanilla JS/HTML/CSS.

## Features

*   **Offline ML and RL training (Python)**: Train models on historical data.
*   **Modular trading environment**: Gym-like interface for RL.
*   **Go backend**: High-performance engine with polymorphic Broker and Agent interfaces.
*   **Structured logging**: JSON-based logging of trades and equity.
*   **Dashboard generation**: Python scripts to aggregate logs into JSON artifacts.
*   **GitHub Pages Dashboard**: Static site (vanilla JS/HTML/CSS) to visualize performance.
*   **Live Stream/VOD**: Embed YouTube videos via configuration.

## Architecture Diagram

```
Historical Data → Python (ML/RL) → Model Artifact
                                  ↓
                      Go Backend Engine (Broker + Agent)
                                  ↓
                         Logs (trades, equity)
                                  ↓
    Python scripts/update_dashboard.py → docs/data/*.json
                                  ↓
              GitHub Pages (HTML + JS + CSS Dashboard)
```

## Repository Structure

```
market-agent-live/
  ml/                          # Python: ML/RL components
    data/
      raw/
      processed/
    envs/
      trading_env.py
    models/
      policy_latest.pt         # placeholder model artifact
    train_rl.py
    train_supervised.py
    backtest.py

  backend/                     # Go: backend runner + services
    config.yaml
    cmd/
      runner/
        main.go
    internal/
      broker/
        broker.go              # interfaces + shared types
        alpaca_paper.go        # stub implementation
        sim_broker.go          # stub implementation
      agent/
        agent.go               # interfaces
        rl_agent.go            # stub implementation
        baseline_agent.go      # stub implementation
      logging/
        logger.go
      engine/
        engine.go              # main trading loop

  sim/
    renderer/
      placeholder.md           # future: godot/other visual sim
    episodes/
      .gitkeep

  logs/
    trades/
      .gitkeep
    equity_curve/
      .gitkeep
    metrics/
      .gitkeep

  scripts/                     # Python: helper scripts
    update_dashboard.py
    update_video.py

  docs/                        # GitHub Pages (main branch, /docs root)
    index.html
    app.js
    style.css
    data/
      summary.json
      history.json
      trades_last_day.json
      video.json

  README.md
```

## How It Works

1.  **Train**: Train models using scripts in `ml/`.
2.  **Run**: Execute the Go backend (`backend/cmd/runner`) to run the trading loop.
3.  **Log**: The backend writes structured logs to `logs/`.
4.  **Update**: Run `scripts/update_dashboard.py` to process logs and update `docs/data/`.
5.  **Publish**: Commit and push changes. GitHub Pages serves the content in `docs/`.

## Getting Started

### Prerequisites

*   Python 3.8+
*   Go 1.18+

### Setup

1.  **Python Environment**:
    ```bash
    python -m venv venv
    source venv/bin/activate
    pip install numpy gym # and other dependencies
    ```

2.  **Go Module**:
    ```bash
    cd backend
    go mod tidy
    ```

### Running Dummy Flows

1.  **Run Python Training Stub**:
    ```bash
    python ml/train_rl.py
    ```

2.  **Run Go Backend Stub**:
    ```bash
    cd backend
    go run cmd/runner/main.go
    ```

3.  **Update Dashboard Data**:
    ```bash
    python scripts/update_dashboard.py
    ```

4.  **View Dashboard Locally**:
    ```bash
    cd docs
    python -m http.server
    # Open http://localhost:8000 in your browser
    ```

## Future Work

*   Real broker integrations (Alpaca, Interactive Brokers).
*   Real RL policy training with stable-baselines3 or similar.
*   Advanced visualizations (interactive charts using Chart.js or D3).
*   Godot or other visual simulation in `/sim/renderer/`.

## License

MIT
