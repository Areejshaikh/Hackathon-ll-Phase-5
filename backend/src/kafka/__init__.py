"""
Kafka integration module for Todo Pro backend
Provides utilities for:
- Producing events to Kafka topics
- Consuming events from Kafka topics
"""

from kafka import KafkaProducer, KafkaConsumer
from typing import Dict, Any, Callable
import json
import os
import threading
import logging

logger = logging.getLogger(__name__)

# Kafka configuration
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
TASK_TOPIC = os.getenv("TASK_TOPIC", "task-events")


class KafkaProducerWrapper:
    def __init__(self):
        self.producer = KafkaProducer(
            bootstrap_servers=[KAFKA_BOOTSTRAP_SERVERS],
            value_serializer=lambda v: json.dumps(v).encode('utf-8'),
            acks='all',  # Wait for all replicas to acknowledge
            retries=3,
            linger_ms=5,  # Small delay to allow batching
        )

    def send_event(self, topic: str, event_data: Dict[str, Any]):
        """Send an event to a Kafka topic"""
        try:
            future = self.producer.send(topic, value=event_data)
            # Block until a single message is sent (or timeout)
            record_metadata = future.get(timeout=10)
            logger.info(f"Event sent to topic {topic}, partition {record_metadata.partition}, offset {record_metadata.offset}")
        except Exception as e:
            logger.error(f"Failed to send event to topic {topic}: {str(e)}")
            raise

    def close(self):
        """Close the producer connection"""
        self.producer.close()


class KafkaConsumerWrapper:
    def __init__(self, topic: str, group_id: str):
        self.topic = topic
        self.consumer = KafkaConsumer(
            topic,
            bootstrap_servers=[KAFKA_BOOTSTRAP_SERVERS],
            group_id=group_id,
            value_deserializer=lambda m: json.loads(m.decode('utf-8')),
            auto_offset_reset='earliest',
            enable_auto_commit=True,
            max_poll_records=10,  # Process records in batches
        )

    def consume_events(self, handler: Callable[[Dict[str, Any]], None]):
        """Consume events from the Kafka topic and process them with the handler"""
        try:
            for message in self.consumer:
                try:
                    event_data = message.value
                    handler(event_data)
                except Exception as e:
                    logger.error(f"Error processing message: {str(e)}")
                    # In a real application, you might want to send to a dead letter queue
                    continue
        except KeyboardInterrupt:
            logger.info("Consumer interrupted")
        finally:
            self.consumer.close()

    def close(self):
        """Close the consumer connection"""
        self.consumer.close()


# Global producer instance
_kafka_producer = None


def get_kafka_producer():
    """Get or create a singleton Kafka producer instance"""
    global _kafka_producer
    if _kafka_producer is None:
        _kafka_producer = KafkaProducerWrapper()
    return _kafka_producer


def send_task_event(event_type: str, task_data: Dict[str, Any]):
    """Send a task-related event to the task events topic"""
    event = {
        "event_type": event_type,
        "task_data": task_data,
        "timestamp": json.dumps(task_data.get("created_at") or task_data.get("updated_at"))
    }
    producer = get_kafka_producer()
    producer.send_event(TASK_TOPIC, event)