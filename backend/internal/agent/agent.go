package agent

// Observation represents the state of the environment perceived by the agent.
type Observation struct {
	Price   float64
	Balance float64
}

// Action represents the decision made by the agent.
type Action struct {
	Type     string // "buy", "sell", "hold"
	Quantity float64
}

// Agent defines the interface for a trading agent.
type Agent interface {
	Decide(observation Observation) (Action, error)
}
