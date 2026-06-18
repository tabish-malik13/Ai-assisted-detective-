import json
import logging
from confluent_kafka import Consumer, KafkaError
from app.config import get_settings
from app.workflow import run_investigation

logger = logging.getLogger("ai-engine")


def start_consumer():
    settings = get_settings()

    consumer = Consumer({
        'bootstrap.servers': settings.kafka_broker,
        'group.id': settings.kafka_consumer_group,
        'auto.offset.reset': 'latest',
        'enable.auto.commit': True,
    })

    consumer.subscribe([settings.kafka_topic_critical])
    logger.info(
        f"kafka consumer active | broker={settings.kafka_broker} "
        f"topic={settings.kafka_topic_critical} group={settings.kafka_consumer_group}"
    )

    try:
        while True:
            msg = consumer.poll(1.0)

            if msg is None:
                continue

            if msg.error():
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    continue
                logger.error(f"kafka error: {msg.error()}")
                break

            try:
                payload = json.loads(msg.value().decode('utf-8'))
                logger.info(
                    f"critical event received | service={payload.get('service')} "
                    f"trace={payload.get('trace_id')} level={payload.get('level')}"
                )
                run_investigation(payload)

            except json.JSONDecodeError as e:
                logger.error(f"invalid JSON payload: {e}")
            except Exception as e:
                logger.error(f"failed to process message: {e}", exc_info=True)

    except KeyboardInterrupt:
        logger.info("consumer interrupted")
    except Exception as e:
        logger.error(f"consumer loop crashed: {e}", exc_info=True)
    finally:
        consumer.close()
        logger.info("kafka consumer closed")
