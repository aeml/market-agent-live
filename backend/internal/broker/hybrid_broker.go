package broker

// HybridBroker combines two brokers: one for data, one for execution.
// This allows using a real broker for live data while simulating execution locally.
type HybridBroker struct {
	DataBroker      Broker
	ExecutionBroker Broker
}

func NewHybridBroker(dataBroker, executionBroker Broker) *HybridBroker {
	return &HybridBroker{
		DataBroker:      dataBroker,
		ExecutionBroker: executionBroker,
	}
}

func (b *HybridBroker) GetLatestData(symbol string) (PriceSnapshot, error) {
	// Delegate data fetching to the DataBroker (e.g., Real Tastytrade)
	return b.DataBroker.GetLatestData(symbol)
}

func (b *HybridBroker) GetPosition(symbol string) (Position, error) {
	// Delegate execution/account state to the ExecutionBroker (e.g., Sim)
	return b.ExecutionBroker.GetPosition(symbol)
}

func (b *HybridBroker) PlaceOrder(order Order) error {
	// Delegate ordering to the ExecutionBroker (e.g., Sim)
	return b.ExecutionBroker.PlaceOrder(order)
}

func (b *HybridBroker) GetEquity() (float64, error) {
	// Delegate equity check to the ExecutionBroker (e.g., Sim)
	return b.ExecutionBroker.GetEquity()
}
