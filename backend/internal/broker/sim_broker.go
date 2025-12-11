package broker

import "fmt"

// SimBroker is a stub implementation for a simulated broker.
type SimBroker struct {
	Balance float64
}

func NewSimBroker(initialBalance float64) *SimBroker {
	return &SimBroker{
		Balance: initialBalance,
	}
}

func (b *SimBroker) GetLatestData(symbol string) (PriceSnapshot, error) {
	// Stub: Return dummy data
	return PriceSnapshot{Symbol: symbol, Price: 100.0, Timestamp: 0}, nil
}

func (b *SimBroker) GetPosition(symbol string) (Position, error) {
	// Stub: Return dummy position
	return Position{Symbol: symbol, Quantity: 10, AvgPrice: 95.0}, nil
}

func (b *SimBroker) PlaceOrder(order Order) error {
	// Stub: Simulate order execution
	fmt.Printf("SimBroker: Placing order %v\n", order)
	return nil
}

func (b *SimBroker) GetEquity() (float64, error) {
	return b.Balance, nil
}
