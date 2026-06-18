package kafka

import (
	"context"
	"log"
	"os"
	"sync"
	"time"

	"github.com/segmentio/kafka-go"
)

var dlqMutex sync.Mutex

type Producer struct {
	criticalWriter *kafka.Writer
	standardWriter *kafka.Writer
}

func NewProducer(broker string) *Producer {
	writerConfig := func(topic string) *kafka.Writer {
		return &kafka.Writer{
			Addr:         kafka.TCP(broker),
			Topic:        topic,
			Balancer:     &kafka.LeastBytes{},
			BatchSize:    100,
			BatchTimeout: 50 * time.Millisecond,
			Async:        true,
		}
	}

	return &Producer{
		criticalWriter: writerConfig("production-critical-logs"),
		standardWriter: writerConfig("production-standard-logs"),
	}
}

func (p *Producer) WriteCritical(payload []byte, traceID string) {
	msg := kafka.Message{Key: []byte(traceID), Value: payload}
	if err := p.criticalWriter.WriteMessages(context.Background(), msg); err != nil {
		log.Printf("kafka write fault (critical): %v", err)
		writeToDLQ(payload)
	}
}

func (p *Producer) WriteStandard(payload []byte, traceID string) {
	msg := kafka.Message{Key: []byte(traceID), Value: payload}
	if err := p.standardWriter.WriteMessages(context.Background(), msg); err != nil {
		log.Printf("kafka write fault (standard): %v", err)
		writeToDLQ(payload)
	}
}

func (p *Producer) Close() {
	p.criticalWriter.Close()
	p.standardWriter.Close()
}

func writeToDLQ(payload []byte) {
	dlqMutex.Lock()
	defer dlqMutex.Unlock()

	f, err := os.OpenFile("dlq.log", os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0644)
	if err != nil {
		log.Printf("failed to open DLQ file: %v", err)
		return
	}
	defer f.Close()

	if _, err := f.Write(append(payload, '\n')); err != nil {
		log.Printf("failed to write to DLQ: %v", err)
	}
}
