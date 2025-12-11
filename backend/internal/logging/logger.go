package logging

import (
"encoding/json"
"fmt"
"os"
"path/filepath"
"time"
)

// Logger handles writing logs to files.
type Logger struct {
LogDir string
}

func NewLogger(logDir string) *Logger {
// Ensure log directory exists
if err := os.MkdirAll(logDir, 0755); err != nil {
fmt.Printf("Warning: could not create log directory %s: %v\n", logDir, err)
}
return &Logger{
LogDir: logDir,
}
}

// LogTrade logs a trade to a file
func (l *Logger) LogTrade(trade interface{}) error {
// Stub: Append trade to trades.json or similar
data, _ := json.Marshal(trade)
fmt.Printf("Logging trade: %s\n", string(data))

// In a real app, append to a file
filename := filepath.Join(l.LogDir, fmt.Sprintf("trades_%s.json", time.Now().Format("2006-01-02")))

// For now just print to stdout to avoid file complexity in stub
_ = filename 

return nil
}

// LogEquity logs the current equity
func (l *Logger) LogEquity(equity float64) error {
// Stub: Append equity to equity.json
fmt.Printf("Logging equity: %f\n", equity)
return nil
}
