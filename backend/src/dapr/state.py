"""
Dapr state management for task caching in the Todo Pro application
"""

from backend.src.dapr import get_dapr_client, get_state, save_state
from typing import Dict, Any, Optional
import json


def save_task_to_state(task_id: str, task_data: Dict[str, Any], store_name: str = "statestore"):
    """
    Save task data to Dapr state store
    """
    state_key = f"task-{task_id}"
    save_state(store_name, state_key, json.dumps(task_data))


def get_task_from_state(task_id: str, store_name: str = "statestore") -> Optional[Dict[str, Any]]:
    """
    Get task data from Dapr state store
    """
    state_key = f"task-{task_id}"
    task_json = get_state(store_name, state_key)
    
    if task_json:
        return json.loads(task_json)
    
    return None


def save_user_tasks_index(user_id: str, task_ids: list, store_name: str = "statestore"):
    """
    Save the list of task IDs for a user to Dapr state store
    """
    state_key = f"user-tasks-{user_id}"
    save_state(store_name, state_key, json.dumps(task_ids))


def get_user_tasks_index(user_id: str, store_name: str = "statestore") -> list:
    """
    Get the list of task IDs for a user from Dapr state store
    """
    state_key = f"user-tasks-{user_id}"
    tasks_json = get_state(store_name, state_key)
    
    if tasks_json:
        return json.loads(tasks_json)
    
    return []


def save_reminder_to_state(reminder_id: str, reminder_data: Dict[str, Any], store_name: str = "statestore"):
    """
    Save reminder data to Dapr state store
    """
    state_key = f"reminder-{reminder_id}"
    save_state(store_name, state_key, json.dumps(reminder_data))


def get_reminder_from_state(reminder_id: str, store_name: str = "statestore") -> Optional[Dict[str, Any]]:
    """
    Get reminder data from Dapr state store
    """
    state_key = f"reminder-{reminder_id}"
    reminder_json = get_state(store_name, state_key)
    
    if reminder_json:
        return json.loads(reminder_json)
    
    return None


def delete_task_from_state(task_id: str, store_name: str = "statestore"):
    """
    Delete task data from Dapr state store
    """
    # In a real implementation, this would use the Dapr client to delete the state
    # For now, we'll just overwrite with None
    state_key = f"task-{task_id}"
    save_state(store_name, state_key, None)


def delete_reminder_from_state(reminder_id: str, store_name: str = "statestore"):
    """
    Delete reminder data from Dapr state store
    """
    # In a real implementation, this would use the Dapr client to delete the state
    # For now, we'll just overwrite with None
    state_key = f"reminder-{reminder_id}"
    save_state(store_name, state_key, None)