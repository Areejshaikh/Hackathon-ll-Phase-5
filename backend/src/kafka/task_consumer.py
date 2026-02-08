"""
Kafka consumer for task events in the Todo Pro application
"""

from backend.src.kafka import KafkaConsumerWrapper
from typing import Dict, Any, Callable
import json
import threading
import logging

logger = logging.getLogger(__name__)


def process_task_event(event_data: Dict[str, Any]):
    """
    Process a task-related event received from Kafka
    """
    event_type = event_data.get("event_type")
    task_data = event_data.get("task_data", {})
    
    logger.info(f"Processing task event: {event_type} for task: {task_data.get('task_id', 'unknown')}")
    
    if event_type == "TASK_CREATED":
        handle_task_created(task_data)
    elif event_type == "TASK_UPDATED":
        handle_task_updated(task_data)
    elif event_type == "TASK_DELETED":
        handle_task_deleted(task_data)
    elif event_type == "REMINDER_CREATED":
        handle_reminder_created(event_data.get("reminder_data", {}))
    elif event_type == "REMINDER_UPDATED":
        handle_reminder_updated(event_data.get("reminder_data", {}))
    elif event_type == "REMINDER_SENT":
        handle_reminder_sent(event_data.get("reminder_data", {}))
    else:
        logger.warning(f"Unknown event type: {event_type}")
    

def handle_task_created(task_data: Dict[str, Any]):
    """
    Handle a task created event
    """
    logger.info(f"Task created: {task_data.get('task_id')} - {task_data.get('title')}")
    # In a real application, this might trigger notifications, update caches, etc.


def handle_task_updated(task_data: Dict[str, Any]):
    """
    Handle a task updated event
    """
    logger.info(f"Task updated: {task_data.get('task_id')}")
    # In a real application, this might update caches, notify subscribers, etc.


def handle_task_deleted(task_data: Dict[str, Any]):
    """
    Handle a task deleted event
    """
    logger.info(f"Task deleted: {task_data.get('task_id')}")
    # In a real application, this might clean up related resources, notify subscribers, etc.


def handle_reminder_created(reminder_data: Dict[str, Any]):
    """
    Handle a reminder created event
    """
    logger.info(f"Reminder created: {reminder_data.get('reminder_id')} for task: {reminder_data.get('task_id')}")
    # In a real application, this might update notification systems, etc.


def handle_reminder_updated(reminder_data: Dict[str, Any]):
    """
    Handle a reminder updated event
    """
    logger.info(f"Reminder updated: {reminder_data.get('reminder_id')}")
    # In a real application, this might update notification systems, etc.


def handle_reminder_sent(reminder_data: Dict[str, Any]):
    """
    Handle a reminder sent event
    """
    logger.info(f"Reminder sent: {reminder_data.get('reminder_id')} for task: {reminder_data.get('task_id')}")
    # In a real application, this might update reminder status, log metrics, etc.


def start_task_event_consumer():
    """
    Start the task event consumer in a separate thread
    """
    def run_consumer():
        consumer = KafkaConsumerWrapper("task-events", "task-event-group")
        try:
            consumer.consume_events(process_task_event)
        except KeyboardInterrupt:
            logger.info("Task event consumer interrupted")
        finally:
            consumer.close()
    
    # Run the consumer in a separate thread
    consumer_thread = threading.Thread(target=run_consumer, daemon=True)
    consumer_thread.start()
    
    logger.info("Task event consumer started")
    
    return consumer_thread