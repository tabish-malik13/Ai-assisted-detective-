package worker

import (
	"encoding/json"
	"log"
	"strings"

	"github.com/tabishmalik/ai-assisted-detective/ingestion/internal/kafka"
	"github.com/tabishmalik/ai-assisted-detective/ingestion/internal/models"
)

type Pool struct {
	jobQueue chan models.LogEntry
	producer *kafka.Producer
}

func NewPool(workerCount int, producer *kafka.Producer) *Pool {
	p := &Pool{
		jobQueue: make(chan models.LogEntry, 50000),
		producer: producer,
	}

	for i := 0; i < workerCount; i++ {
		go p.process(i)
	}

	return p
}

func (p *Pool) Enqueue(job models.LogEntry) bool {
	select {
	case p.jobQueue <- job:
		return true
	default:
		return false
	}
}

func (p *Pool) process(id int) {
	for job := range p.jobQueue {
		RedactPII(&job)

		payload, err := json.Marshal(job)
		if err != nil {
			log.Printf("worker %d: marshal error: %v", id, err)
			continue
		}

		lvl := strings.ToUpper(job.Level)
		if lvl == "FATAL" || lvl == "ERROR" {
			p.producer.WriteCritical(payload, job.TraceID)
		} else {
			p.producer.WriteStandard(payload, job.TraceID)
		}
	}
}
