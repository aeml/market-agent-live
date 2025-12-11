package agent

import "fmt"

// RLAgent is a stub implementation for an RL-based agent.
type RLAgent struct {
	ModelPath string
}

func NewRLAgent(modelPath string) *RLAgent {
	return &RLAgent{
		ModelPath: modelPath,
	}
}

func (a *RLAgent) Decide(observation Observation) (Action, error) {
	// Stub: Load model and infer action
	fmt.Printf("RLAgent: Deciding based on observation %v\n", observation)
	return Action{Type: "hold", Quantity: 0}, nil
}
