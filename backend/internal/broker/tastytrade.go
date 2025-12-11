package broker

import (
	"bytes"
	"encoding/json"
	"fmt"
	"net/http"
	"time"
)

const (
	BaseURLSandbox = "https://api.cert.tastyworks.com"
	BaseURLLive    = "https://api.tastyworks.com"
)

// TastytradeBroker implements the Broker interface for Tastytrade.
type TastytradeBroker struct {
	BaseURL      string
	AccountID    string
	Username     string
	Password     string
	SessionToken string
	HTTPClient   *http.Client
}

// NewTastytradeBroker creates a new Tastytrade broker instance.
// Note: In a real app, you would handle session management/refreshing more robustly.
func NewTastytradeBroker(username, password, accountID string, isSandbox bool) *TastytradeBroker {
	baseURL := BaseURLLive
	if isSandbox {
		baseURL = BaseURLSandbox
	}

	return &TastytradeBroker{
		BaseURL:    baseURL,
		Username:   username,
		Password:   password,
		AccountID:  accountID,
		HTTPClient: &http.Client{Timeout: 10 * time.Second},
	}
}

// Authenticate obtains a session token.
func (b *TastytradeBroker) Authenticate() error {
	url := fmt.Sprintf("%s/sessions", b.BaseURL)
	payload := map[string]string{
		"login":    b.Username,
		"password": b.Password,
	}
	jsonPayload, _ := json.Marshal(payload)

	resp, err := b.HTTPClient.Post(url, "application/json", bytes.NewBuffer(jsonPayload))
	if err != nil {
		return fmt.Errorf("auth request failed: %w", err)
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusCreated && resp.StatusCode != http.StatusOK {
		return fmt.Errorf("auth failed with status: %d", resp.StatusCode)
	}

	var result struct {
		Data struct {
			SessionToken string `json:"session-token"`
		} `json:"data"`
	}

	if err := json.NewDecoder(resp.Body).Decode(&result); err != nil {
		return fmt.Errorf("failed to decode auth response: %w", err)
	}

	b.SessionToken = result.Data.SessionToken
	return nil
}

func (b *TastytradeBroker) getAuthHeaders() http.Header {
	header := http.Header{}
	header.Set("Authorization", b.SessionToken)
	header.Set("Content-Type", "application/json")
	return header
}

// GetLatestData returns the latest price for a symbol.
// Note: Tastytrade uses DXLink (WebSocket) for streaming data.
// This REST stub is a placeholder as there is no simple "get quote" REST endpoint.
func (b *TastytradeBroker) GetLatestData(symbol string) (PriceSnapshot, error) {
	if b.SessionToken == "" {
		if err := b.Authenticate(); err != nil {
			return PriceSnapshot{}, err
		}
	}

	// TODO: Implement DXLink WebSocket client for real-time data.
	// For now, we return a dummy snapshot to satisfy the interface.
	fmt.Printf("Tastytrade: GetLatestData for %s (Stub - requires DXLink)\n", symbol)

	return PriceSnapshot{
		Symbol:    symbol,
		Price:     0.0, // Placeholder
		Timestamp: time.Now().Unix(),
	}, nil
}

// GetPosition returns the current position for a symbol.
func (b *TastytradeBroker) GetPosition(symbol string) (Position, error) {
	if b.SessionToken == "" {
		if err := b.Authenticate(); err != nil {
			return Position{}, err
		}
	}

	url := fmt.Sprintf("%s/accounts/%s/positions", b.BaseURL, b.AccountID)
	req, _ := http.NewRequest("GET", url, nil)
	req.Header = b.getAuthHeaders()

	resp, err := b.HTTPClient.Do(req)
	if err != nil {
		return Position{}, err
	}
	defer resp.Body.Close()

	// Simplified response parsing
	var result struct {
		Data struct {
			Items []struct {
				Symbol   string `json:"symbol"`
				Quantity string `json:"quantity"` // API returns string
				// Add other fields as needed
			} `json:"items"`
		} `json:"data"`
	}

	if err := json.NewDecoder(resp.Body).Decode(&result); err != nil {
		return Position{}, err
	}

	// Find the symbol
	for _, item := range result.Data.Items {
		if item.Symbol == symbol {
			// Parse quantity string to float
			// For scaffolding, we just return a dummy if found
			return Position{
				Symbol:   symbol,
				Quantity: 1.0, // Placeholder parsing
				AvgPrice: 0.0,
			}, nil
		}
	}

	return Position{Symbol: symbol, Quantity: 0, AvgPrice: 0}, nil
}

// PlaceOrder places an order.
func (b *TastytradeBroker) PlaceOrder(order Order) error {
	if b.SessionToken == "" {
		if err := b.Authenticate(); err != nil {
			return err
		}
	}

	url := fmt.Sprintf("%s/accounts/%s/orders", b.BaseURL, b.AccountID)

	// Construct payload (simplified)
	payload := map[string]interface{}{
		"time-in-force": "Day",
		"order-type":    "Market", // Simplified mapping
		"price-effect":  "Debit",  // Simplified
		"legs": []map[string]interface{}{
			{
				"instrument-type": "Equity",
				"symbol":          order.Symbol,
				"quantity":        order.Quantity,
				"action":          "Buy_to_Open", // Simplified mapping
			},
		},
	}

	jsonPayload, _ := json.Marshal(payload)
	req, _ := http.NewRequest("POST", url, bytes.NewBuffer(jsonPayload))
	req.Header = b.getAuthHeaders()

	resp, err := b.HTTPClient.Do(req)
	if err != nil {
		return err
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusCreated && resp.StatusCode != http.StatusOK {
		// Read body for error details
		// buf := new(bytes.Buffer)
		// buf.ReadFrom(resp.Body)
		// fmt.Println(buf.String())
		return fmt.Errorf("order placement failed with status: %d", resp.StatusCode)
	}

	fmt.Printf("Tastytrade: Order placed for %s\n", order.Symbol)
	return nil
}

// GetEquity returns the account equity.
func (b *TastytradeBroker) GetEquity() (float64, error) {
	if b.SessionToken == "" {
		if err := b.Authenticate(); err != nil {
			return 0, err
		}
	}

	url := fmt.Sprintf("%s/accounts/%s/balances", b.BaseURL, b.AccountID)
	req, _ := http.NewRequest("GET", url, nil)
	req.Header = b.getAuthHeaders()

	resp, err := b.HTTPClient.Do(req)
	if err != nil {
		return 0, err
	}
	defer resp.Body.Close()

	var result struct {
		Data struct {
			Equity string `json:"equity"` // API returns string
		} `json:"data"`
	}

	if err := json.NewDecoder(resp.Body).Decode(&result); err != nil {
		return 0, err
	}

	// Parse equity string to float
	// For scaffolding, return dummy
	return 10000.0, nil
}
