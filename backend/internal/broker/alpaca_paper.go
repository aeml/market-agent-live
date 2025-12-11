package broker

import "fmt"

// AlpacaPaperBroker is a stub implementation for Alpaca paper trading.
type AlpacaPaperBroker struct {
	APIKey    string
	APISecret string
}

func NewAlpacaPaperBroker(apiKey, apiSecret string) *AlpacaPaperBroker {
	return &AlpacaPaperBroker{
		APIKey:    apiKey,
		APISecret: apiSecret,
	}
}

func (b *AlpacaPaperBroker) GetLatestData(symbol string) (PriceSnapshot, error) {
	// Stub: Call Alpaca API
	return PriceSnapshot{Symbol: symbol, Price: 150.0, Timestamp: 0}, nil
}

func (b *AlpacaPaperBroker) GetPosition(symbol string) (Position, error) {
	// Stub: Call Alpaca API
	return Position{Symbol: symbol, Quantity: 0, AvgPrice: 0}, nil
}

func (b *AlpacaPaperBroker) PlaceOrder(order Order) error {
	// Stub: Call Alpaca API
	fmt.Printf("Alpaca: Placing order %v\n", order)
	return nil
}

func (b *AlpacaPaperBroker) GetEquity() (float64, error) {
	// Stub: Call Alpaca API
	return 100000.0, nil
}
