"""
Lightweight standalone test script to verify the Python Kafka consumer
can successfully read messages from the 'production-critical-logs' topic.

This script has minimal dependencies (only confluent-kafka) so it can
run without the full AI engine stack (LangGraph, Milvus, etc.).

Usage:
    pip install confluent-kafka
    python test_consumer.py
"""
import os
import json
import signal
import sys
from confluent_kafka import Consumer, KafkaError

broker = os.getenv("KAFKA_BROKER", "localhost:9092")

print("=" * 60)
print("🐍 PYTHON KAFKA CONSUMER TEST")
print("=" * 60)
print(f"Broker: {broker}")
print(f"Topic:  production-critical-logs")
print(f"Group:  test-consumer-group")
print("=" * 60)

c = Consumer({
    'bootstrap.servers': broker,
    'group.id': 'test-consumer-group',
    'auto.offset.reset': 'earliest'  # Read ALL messages from the beginning
})

c.subscribe(['production-critical-logs'])

print("⏳ Listening for messages (will auto-exit after 15 seconds of silence)...")
print()

message_count = 0
empty_polls = 0
MAX_EMPTY_POLLS = 15  # Exit after 15 seconds of no new messages

def signal_handler(sig, frame):
    print(f"\n🛑 Interrupted. Total messages consumed: {message_count}")
    c.close()
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

try:
    while empty_polls < MAX_EMPTY_POLLS:
        msg = c.poll(1.0)
        if msg is None:
            empty_polls += 1
            continue
        if msg.error():
            if msg.error().code() == KafkaError._PARTITION_EOF:
                empty_polls += 1
                continue
            else:
                print(f"❌ Kafka Error: {msg.error()}")
                break

        empty_polls = 0  # Reset on successful message
        message_count += 1

        try:
            payload = json.loads(msg.value().decode('utf-8'))
            print(f"📨 Message #{message_count}:")
            print(f"   Trace ID : {payload.get('trace_id')}")
            print(f"   Service  : {payload.get('service')}")
            print(f"   Level    : {payload.get('level')}")
            print(f"   Message  : {payload.get('message')}")
            print(f"   Metadata : {json.dumps(payload.get('metadata', {}))}")
            print()
        except Exception as e:
            print(f"⚠️  Raw message (could not parse JSON): {msg.value()}")
            print()

except Exception as e:
    print(f"❌ Consumer crashed: {e}")
finally:
    c.close()

print("=" * 60)
print(f"✅ Done. Total messages consumed from critical topic: {message_count}")
if message_count > 0:
    print("🎉 Python consumer successfully consumed from Kafka!")
else:
    print("⚠️  No messages found. Make sure the Go service has published logs first.")
print("=" * 60)
