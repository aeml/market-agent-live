package main

import (
	"bufio"
	"context"
	"fmt"
	"log"
	"os"
	"strings"

	"market-agent-live/backend/internal/agent"
	"market-agent-live/backend/internal/broker"
	"market-agent-live/backend/internal/engine"
	"market-agent-live/backend/internal/logging"
)

// loadEnv reads a .env file and sets environment variables
func loadEnv(filename string) error {
	file, err := os.Open(filename)
	if err != nil {
		return err
	}
	defer file.Close()

	scanner := bufio.NewScanner(file)
	for scanner.Scan() {
		line := scanner.Text()
		if strings.TrimSpace(line) == "" || strings.HasPrefix(line, "#") {
			continue
		}
		parts := strings.SplitN(line, "=", 2)
		if len(parts) == 2 {
			key := strings.TrimSpace(parts[0])
			value := strings.TrimSpace(parts[1])
			os.Setenv(key, value)
		}
	}
	return scanner.Err()
}

func main() {
	fmt.Println("Starting Market Agent Live Backend...")

	// 1. Load Environment Variables
	// Try to load from .env file in the root or current directory
	// Adjust path as needed based on where you run the binary from
	if err := loadEnv("../../.env"); err != nil {
		fmt.Println("Warning: Could not load ../../.env file, relying on existing env vars or defaults")
	}

	// 2. Initialize Components
	// Setup for Hybrid Mode: Real Data + Sim Execution

	// A. Data Source: Real Tastytrade (Live Environment)
	tastyUsername := os.Getenv("TASTY_USERNAME")
	tastyPassword := os.Getenv("TASTY_PASSWORD")
	tastyAccountID := os.Getenv("TASTY_ACCOUNT_ID")

	if tastyUsername == "" || tastyPassword == "" {
		log.Fatal("Error: TASTY_USERNAME and TASTY_PASSWORD must be set in .env")
	}

	tastyBroker := broker.NewTastytradeBroker(
		tastyUsername,
		tastyPassword,
		tastyAccountID,
		false, // isSandbox = false (LIVE)
	) // B. Execution Source: Local Simulation
	simBroker := broker.NewSimBroker(10000.0)

	// C. Hybrid Broker: Combines them
	// Uses Tastytrade for Data, SimBroker for Orders/Equity
	hybridBroker := broker.NewHybridBroker(tastyBroker, simBroker)

	agnt := agent.NewBaselineAgent()
	logger := logging.NewLogger("../../logs")

	// 3. Create Engine
	// Pass the hybrid broker to the engine
	eng := engine.NewEngine(hybridBroker, agnt, logger) // 4. Run Once
	ctx := context.Background()
	if err := eng.RunOnce(ctx); err != nil {
		log.Fatalf("Engine run failed: %v", err)
	}

	fmt.Println("Backend finished successfully.")
}
