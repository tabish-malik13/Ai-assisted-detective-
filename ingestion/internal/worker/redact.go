package worker

import (
	"regexp"

	"github.com/tabishmalik/ai-assisted-detective/ingestion/internal/models"
)

var (
	emailRegex      = regexp.MustCompile(`[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}`)
	creditCardRegex = regexp.MustCompile(`\b(?:\d[ -]*?){13,16}\b`)
)

func RedactPII(entry *models.LogEntry) {
	entry.Message = emailRegex.ReplaceAllString(entry.Message, "[REDACTED_EMAIL]")
	entry.Message = creditCardRegex.ReplaceAllString(entry.Message, "[REDACTED_CC]")

	for k, v := range entry.Metadata {
		if strVal, ok := v.(string); ok {
			strVal = emailRegex.ReplaceAllString(strVal, "[REDACTED_EMAIL]")
			strVal = creditCardRegex.ReplaceAllString(strVal, "[REDACTED_CC]")
			entry.Metadata[k] = strVal
		}
	}
}
