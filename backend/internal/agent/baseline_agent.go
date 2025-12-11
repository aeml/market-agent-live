package agent

import "fmt"

// BaselineAgent is a stub implementation for a simple rule-based agent.
type BaselineAgent struct{}

func NewBaselineAgent() *BaselineAgent {
	return &BaselineAgent{}
}

func (a *BaselineAgent) Decide(observation Observation) (Action, error) {
	// Stub: Simple logic (e.g., buy if price < X)
	fmt.Printf("BaselineAgent: Deciding based on observation %v\n", observation)
	return Action{Type: "buy", Quantity: 1}, nil
}
