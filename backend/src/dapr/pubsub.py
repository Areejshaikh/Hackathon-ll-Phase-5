"""
Dapr pub/sub integration for task notifications in the Todo Pro application
"""

from backend.src.dapr import publish_event, get_dapr_client
from typing import Dict, Any
import json


def publish_task_created_event(task_data: Dict[str, Any]):
    """
    Publish a task created event via Dapr pub/sub
    """
    event_data = {
        "event_type": "TASK_CREATED",
        "task_data": task_data,
        "timestamp": task_data.get("created_at")
    }
    
    # Publish to the task-events topic
    publish_event("task-pubsub", "task-events", event_data)


def publish_task_updated_event(task_data: Dict[str, Any]):
    """
    Publish a task updated event via Dapr pub/sub
    """
    event_data = {
        "event_type": "TASK_UPDATED",
        "task_data": task_data,
        "timestamp": task_data.get("updated_at")
    }
    
    # Publish to the task-events topic
    publish_event("task-pubsub", "task-events", event_data)


def publish_reminder_created_event(reminder_data: Dict[str, Any]):
    """
    Publish a reminder created event via Dapr pub/sub
    """
    event_data = {
        "event_type": "REMINDER_CREATED",
        "reminder_data": reminder_data,
        "timestamp": reminder_data.get("created_at")
    }
    
    # Publish to the reminder-events topic
    publish_event("task-pubsub", "reminder-events", event_data)


def publish_reminder_sent_event(reminder_data: Dict[str, Any]):
    """
    Publish a reminder sent event via Dapr pub/sub
    """
    event_data = {
        "event_type": "REMINDER_SENT",
        "reminder_data": reminder_data,
        "timestamp": reminder_data.get("sent_time")
    }
    
    # Publish to the reminder-events topic
    publish_event("task-pubsub", "reminder-events", event_data)


def subscribe_to_task_events(handler_func):
    """
    Subscribe to task events via Dapr pub/sub
    Note: This is a conceptual function - actual subscription would be handled by Dapr sidecar
    """
    # In a real Dapr implementation, this would register the handler
    # with the Dapr pub/sub component
    pass