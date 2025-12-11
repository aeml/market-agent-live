package engine

import (
	"context"
	"fmt"
	"market-agent-live/backend/internal/agent"
	"market-agent-live/backend/internal/broker"
	"market-agent-live/backend/internal/logging"
)

// Engine coordinates the trading loop.
type Engine struct {
	Broker broker.Broker
	Agent  agent.Agent
	Logger *logging.Logger
}

func NewEngine(b broker.Broker, a agent.Agent, l *logging.Logger) *Engine {
	return &Engine{
		Broker: b,
		Agent:  a,
		Logger: l,
	}
}

func (e *Engine) RunOnce(ctx context.Context) error {
	fmt.Println("Engine: Starting RunOnce...")

	// 1. Get latest data
	snapshot, err := e.Broker.GetLatestData("AAPL") // Hardcoded symbol for now
	if err != nil {
		return fmt.Errorf("failed to get data: %w", err)
	}
	fmt.Printf("Engine: Got data for %s: %f\n", snapshot.Symbol, snapshot.Price)

	// 2. Get account info
	equity, err := e.Broker.GetEquity()
	if err != nil {
		return fmt.Errorf("failed to get equity: %w", err)
	}

	// 3. Build Observation
	obs := agent.Observation{
		Price:   snapshot.Price,
		Balance: equity,
	}

	// 4. Ask Agent to decide
	action, err := e.Agent.Decide(obs)
	if err != nil {
		return fmt.Errorf("agent failed to decide: %w", err)
	}
	fmt.Printf("Engine: Agent decided to %s %f\n", action.Type, action.Quantity)

	// 5. Execute Order (if needed)
	if action.Type != "hold" {
		order := broker.Order{
			Symbol:   snapshot.Symbol,
			Quantity: action.Quantity,
			Side:     action.Type,
			Type:     "market",
		}
		if err := e.Broker.PlaceOrder(order); err != nil {
			return fmt.Errorf("failed to place order: %w", err)
		}

		// 6. Log Trade
		e.Logger.LogTrade(order)
	}

	// 7. Log Equity
	e.Logger.LogEquity(equity)

	fmt.Println("Engine: RunOnce complete.")
	return nil
}
