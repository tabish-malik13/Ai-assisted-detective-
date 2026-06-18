package models

type LogEntry struct {
	TraceID   string                 `json:"trace_id" binding:"required"`
	Level     string                 `json:"level" binding:"required"`
	Service   string                 `json:"service" binding:"required"`
	Message   string                 `json:"message" binding:"required"`
	Timestamp string                 `json:"timestamp" binding:"required"`
	Metadata  map[string]interface{} `json:"metadata"`
}
