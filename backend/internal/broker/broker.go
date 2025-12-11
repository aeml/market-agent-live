package broker

// PriceSnapshot represents the market data for a symbol at a specific time.
type PriceSnapshot struct {
	Symbol    string
	Price     float64
	Timestamp int64
}

// Position represents the current holding of a symbol.
type Position struct {
	Symbol   string
	Quantity float64
	AvgPrice float64
}

// Order represents a request to buy or sell.
type Order struct {
	Symbol   string
	Quantity float64
	Side     string // "buy" or "sell"
	Type     string // "market" or "limit"
}

// Broker defines the interface for interacting with a brokerage (simulated or real).
type Broker interface {
	GetLatestData(symbol string) (PriceSnapshot, error)
	GetPosition(symbol string) (Position, error)
	PlaceOrder(order Order) error
	GetEquity() (float64, error)
}
