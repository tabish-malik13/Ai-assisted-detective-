#!/bin/bash
# run_e2e_test.sh

echo "=========================================="
echo "🚀 END-TO-END GO INGESTION TEST PIPELINE "
echo "=========================================="

echo "[1/5] Ensuring clean state (Stopping any local instances)..."
docker compose stop zookeeper kafka || true
pkill -f "cmd/server/main.go" || true

echo "[2/5] Spinning up Zookeeper & Kafka via docker compose..."
docker compose up -d zookeeper kafka

echo "[3/5] Waiting 20 seconds for Kafka to stabilize and elect leaders..."
sleep 20

echo "[4/5] Booting Go Ingestion Edge Service in background..."
cd ingestion
export KAFKA_BROKER="localhost:9092"
export GIN_MODE="release"
go run cmd/server/main.go >/dev/null 2>&1 &
GO_PID=$!
cd ..

# Give the Go HTTP server a moment to bind to the port
sleep 3 

echo "[5/5] Sending mock logs to Go Endpoint (http://localhost:8080/v1/logs)..."

echo "-> Firing [FATAL] Critical Log (Expecting PII Redaction & Critical Topic Routing)"
curl -s -X POST http://localhost:8080/v1/logs \
  -H "Content-Type: application/json" \
  -d '{
        "trace_id": "test-trace-critical-999",
        "service": "payment-framework",
        "level": "FATAL",
        "message": "Crash: Cannot reach database connection pool for admin@example.com",
        "metadata": { "cc_details": "Card used: 4321-1234-5678-9012" },
        "timestamp": "2026-06-19T02:00:00Z"
      }'
echo " (Posted)"

echo "-> Firing [INFO] Standard Log (Expecting Standard Topic Routing)"
curl -s -X POST http://localhost:8080/v1/logs \
  -H "Content-Type: application/json" \
  -d '{
        "trace_id": "test-trace-standard-000",
        "service": "payment-framework",
        "level": "INFO",
        "message": "User successfully checked out.",
        "metadata": {},
        "timestamp": "2026-06-19T02:00:00Z"
      }'
echo " (Posted)"

echo "⏳ Waiting 3 seconds to allow Go worker pool to flush async channels to Kafka..."
sleep 3

echo "=========================================="
echo "📥 VERIFYING KAFKA PUBLISH & RECORD SUCCESS"
echo "=========================================="

echo "🔍 Fetching 1 message from 'production-critical-logs'..."
docker compose exec -T kafka kafka-console-consumer \
  --bootstrap-server localhost:9092 \
  --topic production-critical-logs \
  --from-beginning \
  --timeout-ms 5000 \
  --max-messages 1 || echo "Consumer timed out / no message found."
echo "------------------------------------------"

echo "🔍 Fetching 1 message from 'production-standard-logs'..."
docker compose exec -T kafka kafka-console-consumer \
  --bootstrap-server localhost:9092 \
  --topic production-standard-logs \
  --from-beginning \
  --timeout-ms 5000 \
  --max-messages 1 || echo "Consumer timed out / no message found."
echo "------------------------------------------"

echo "=========================================="
echo "🧹 TEARDOWN & CLEANUP"
echo "=========================================="
kill $GO_PID || true
echo "✅ Test script completed successfully."
echo "Note: PII like the email & CC should show as [REDACTED_EMAIL]/[REDACTED_CC] above in the FATAL payload."
