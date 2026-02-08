"""
Kafka producer for task events in the Todo Pro application
"""

from backend.src.kafka import KafkaProducerWrapper, get_kafka_producer
from typing import Dict, Any
import json


def send_task_created_event(task_data: Dict[str, Any]):
    """
    Send a task created event to the Kafka topic
    """
    event = {
        "event_type": "TASK_CREATED",
        "task_data": task_data,
        "timestamp": json.dumps(task_data.get("created_at") or task_data.get("updated_at"))
    }
    producer = get_kafka_producer()
    producer.send_event("task-events", event)


def send_task_updated_event(task_data: Dict[str, Any]):
    """
    Send a task updated event to the Kafka topic
    """
    event = {
        "event_type": "TASK_UPDATED",
        "task_data": task_data,
        "timestamp": json.dumps(task_data.get("updated_at"))
    }
    producer = get_kafka_producer()
    producer.send_event("task-events", event)


def send_task_deleted_event(task_id: str, user_id: str):
    """
    Send a task deleted event to the Kafka topic
    """
    event = {
        "event_type": "TASK_DELETED",
        "task_data": {
            "task_id": task_id,
            "user_id": user_id
        },
        "timestamp": json.dumps(task_data.get("updated_at"))
    }
    producer = get_kafka_producer()
    producer.send_event("task-events", event)


def send_reminder_created_event(reminder_data: Dict[str, Any]):
    """
    Send a reminder created event to the Kafka topic
    """
    event = {
        "event_type": "REMINDER_CREATED",
        "reminder_data": reminder_data,
        "timestamp": json.dumps(reminder_data.get("created_at"))
    }
    producer = get_kafka_producer()
    producer.send_event("task-events", event)


def send_reminder_updated_event(reminder_data: Dict[str, Any]):
    """
    Send a reminder updated event to the Kafka topic
    """
    event = {
        "event_type": "REMINDER_UPDATED",
        "reminder_data": reminder_data,
        "timestamp": json.dumps(reminder_data.get("updated_at"))
    }
    producer = get_kafka_producer()
    producer.send_event("task-events", event)


def send_reminder_sent_event(reminder_id: str, task_id: str, user_id: str):
    """
    Send a reminder sent event to the Kafka topic
    """
    event = {
        "event_type": "REMINDER_SENT",
        "reminder_data": {
            "reminder_id": reminder_id,
            "task_id": task_id,
            "user_id": user_id
        },
        "timestamp": json.dumps(task_data.get("updated_at"))
    }
    producer = get_kafka_producer()
    producer.send_event("task-events", event)